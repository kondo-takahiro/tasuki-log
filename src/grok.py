"""Grok API（X検索つき）で、その日の一言を作る"""
import datetime as dt
import json
import os
import re

import requests
from pathlib import Path

API_URL = "https://api.x.ai/v1/responses"
ROOT = Path(__file__).resolve().parent.parent
COST_FILE = ROOT / "data/cost.json"
# 料金の目安（ドル）。実際の請求は console.x.ai で確認する
X_SEARCH_USD = 0.005           # X検索1回
IN_TOKEN_USD = 1.25 / 1_000_000
OUT_TOKEN_USD = 2.5 / 1_000_000
BUDGET_USD = float(os.environ.get("MONTHLY_BUDGET_USD") or 7.5)  # 月の上限（約1,200円）
MAX_TOOL_CALLS = int(os.environ.get("GROK_MAX_TOOL_CALLS") or 8)
MAX_TURNS = int(os.environ.get("GROK_MAX_TURNS") or 3)  # 検索→考えるの往復回数（増えるほど高くなる）
DEFAULT_MODEL = "grok-4-1-fast-reasoning"  # 入力0.20ドル/100万トークン（grok-4.7 の10分の1）


def _month():
    return dt.date.today().strftime("%Y-%m")


def _costs():
    return json.loads(COST_FILE.read_text()) if COST_FILE.exists() else {}


def spent_this_month():
    return _costs().get(_month(), 0.0)


def _record(usd):
    c = _costs()
    c[_month()] = round(c.get(_month(), 0.0) + usd, 4)
    COST_FILE.write_text(json.dumps(c, indent=1))

RULES = """
ルール:
- X検索で見つかった、大学・陸上部の公式アカウントや報道機関の投稿だけを根拠にする
- 数字・記録・順位・選手名は、検索結果にはっきり書かれているものだけを使う。推測や創作は禁止
- 確かな情報が見つからなければ、その項目は空文字 "" にする
- 誹謗中傷やけがの憶測など、選手を傷つける内容は書かない
- 出力は次のJSONだけ。前置きやコードブロックは付けない
"""


def _extract_text(resp):
    if isinstance(resp.get("output_text"), str):
        return resp["output_text"]
    parts = []
    for item in resp.get("output", []):
        for c in item.get("content", []) or []:
            if c.get("type") in ("output_text", "text") and c.get("text"):
                parts.append(c["text"])
    return "\n".join(parts)


def _parse_json(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return {}


def _latest_model(key):
    """使えるモデルの一覧から、安い fast 系のいちばん新しいものを選ぶ"""
    r = requests.get("https://api.x.ai/v1/models", timeout=30,
                     headers={"Authorization": f"Bearer {key}"})
    r.raise_for_status()
    ids = [m["id"] for m in r.json().get("data", [])
           if m["id"].startswith("grok-4") and "fast" in m["id"] and "image" not in m["id"]]
    ids.sort(key=lambda x: [int(n) for n in re.findall(r"\d+", x)], reverse=True)
    return ids[0] if ids else None


def ask(prompt, tools=None, budget=None, require_x_sources=True):
    """Grokが失敗しても投稿は止めない（一言なしで投稿する）"""
    try:
        return _ask(prompt, tools=tools, budget=budget, require_x_sources=require_x_sources)
    except Exception as e:  # noqa: BLE001
        print("⚠ Grokの呼び出しに失敗したので、一言なしで進めます:", e)
        return {}


def _ask(prompt, model=None, tools=None, budget=None, require_x_sources=True):
    key = os.environ.get("XAI_API_KEY")
    if not key or os.environ.get("SKIP_GROK") == "1":
        return {}
    budget = BUDGET_USD if budget is None else budget
    spent = spent_this_month()
    if spent >= budget:
        print(f"今月のGrok利用額の目安が上限に達したため（{spent:.2f}/{budget}ドル）、Grokを使いません")
        return {}
    today = dt.date.today()
    model = model or os.environ.get("GROK_MODEL") or DEFAULT_MODEL
    body = {
        "model": model,
        "input": [{"role": "user", "content": prompt}],
        "max_tool_calls": MAX_TOOL_CALLS,
        "max_turns": MAX_TURNS,
        "tools": tools or [{
            "type": "x_search",
            "from_date": os.environ.get("SEARCH_FROM", "2026-01-04"),  # 前回の箱根駅伝のあとから
            "to_date": (today + dt.timedelta(days=1)).isoformat(),
        }],
    }
    r = requests.post(API_URL, json=body, timeout=180,
                      headers={"Authorization": f"Bearer {key}"})
    if r.status_code == 400 and ("max_tool_calls" in r.text or "max_turns" in r.text):
        print("上限の指定が使えないため、外して再実行します:", r.text[:200])
        body.pop("max_tool_calls", None)
        body.pop("max_turns", None)
        r = requests.post(API_URL, json=body, timeout=180,
                          headers={"Authorization": f"Bearer {key}"})
    if r.status_code == 404 and "model" in r.text.lower() and not os.environ.get("GROK_MODEL_RETRIED"):
        os.environ["GROK_MODEL_RETRIED"] = "1"
        new = _latest_model(key)
        print(f"モデル {model} が使えないため {new} で再実行します")
        if new and new != model:
            return _ask(prompt, new, tools=tools, budget=budget, require_x_sources=require_x_sources)
    if r.status_code >= 300:
        raise RuntimeError(f"{r.status_code}: {r.text[:500]}")
    data = r.json()
    usage = (data.get("usage") or {}).get("server_side_tool_usage_details")
    u0 = data.get("usage") or {}
    if u0.get("cost_in_usd_ticks"):
        est = u0["cost_in_usd_ticks"] / 1e10  # xAIが返す実際の請求額（1ドル=100億ticks）
    else:
        est = ((usage or {}).get("x_search_calls", 0) * X_SEARCH_USD
               + (u0.get("input_tokens") or 0) * IN_TOKEN_USD
               + (u0.get("output_tokens") or 0) * OUT_TOKEN_USD)
    _record(est)
    print(f"今回の料金 {est:.3f}ドル／今月の合計 {spent_this_month():.2f}ドル（上限 {BUDGET_USD}ドル）")
    print("使用モデル:", data.get("model", model))
    u = data.get("usage") or {}
    print("トークン使用量: 入力", u.get("input_tokens"), "／出力", u.get("output_tokens"),
          "／料金(記載があれば)", u.get("cost_in_usd_ticks") or u.get("cost"))
    cites = data.get("citations") or []
    for item in data.get("output", []):
        for c in item.get("content", []) or []:
            for a in c.get("annotations", []) or []:
                if a.get("url"):
                    cites.append(a["url"])
    print("参照した投稿:")
    for u in dict.fromkeys(cites):
        print("  ", u)
    if usage:
        print("X検索の使用量:", usage)
    raw = _extract_text(data)
    out = _parse_json(raw)
    if not out.get("topic"):
        # 一言が空になった理由を後で調べられるように、Grokの返事を残す
        print("Grokの返事（一言なし）:", raw[:600].replace("\n", " "))
    if not require_x_sources:
        out["_citations"] = list(dict.fromkeys(cites))
        return out
    srcs = out.get("sources") or ([out["source"]] if out.get("source") else [])
    srcs = [_x_url(u) for u in srcs if isinstance(u, str)]
    srcs = [u for u in srcs if u]
    out["sources"] = srcs
    print("一言の根拠:", ", ".join(srcs) or "（なし）")
    if out.get("topic") and not srcs:
        print("⚠ 根拠のURLがないので、一言は使いません")
        out["topic"] = ""
    return out


def _x_url(u):
    """Xの投稿URLを https://x.com/... の形にそろえる（twitter.com や https なしも受け付ける）"""
    u = u.strip()
    m = re.match(r"^(?:https?://)?(?:www\.|mobile\.)?(?:x|twitter)\.com/(\S+)$", u)
    return f"https://x.com/{m.group(1)}" if m else ""


def school_topic(school, stats):
    prompt = f"""あなたは箱根駅伝の情報を発信するXアカウント「襷ログ」の編集者です。
第103回箱根駅伝（2027年1月2日・3日）に出場する「{school}」陸上競技部（長距離・駅伝）について、
前回の箱根駅伝（2026年1月）からこの1年の歩みをX検索で調べ、カウントダウン投稿に添える文章を作ってください。

文章の中身:
- この1年を通した総括（チームの流れ、主力の成長や記録、新戦力など）を中心にする
- 直近で特に注目すべき動き（大きな記録、主力の復帰など）があれば、それも短く添える
- 細かい記録会の結果を並べるのではなく、ファンが「今年のこのチームはこうだ」と分かる内容にする
- 選手の発言は「」でそのまま引用せず、要約する
すでに分かっている成績: {"／".join(stats)}（これは繰り返さない）
{RULES}
{{"catch": "画像に入れる短い見出し（18文字以内）", "topic": "投稿本文に入れる1〜2文（80文字以内）", "sources": ["topicの根拠にしたXの投稿のURL（1〜3件）"]}}
"""
    return ask(prompt)


def general_topic(days):
    prompt = f"""あなたは箱根駅伝の情報を発信するXアカウント「襷ログ」の編集者です。
第103回箱根駅伝（2027年1月2日・3日）まであと{days}日です。
X検索で直近の箱根駅伝の話題（区間エントリー、注目選手、優勝争いなど）を1つ選び、カウントダウン投稿用の文章を作ってください。
{RULES}
{{"title": "話題の見出し（10文字以内）", "catch": "画像に入れる短い一言（18文字以内）", "topic": "投稿本文に入れる1〜2文（80文字以内）", "sources": ["topicの根拠にしたXの投稿のURL（1〜3件）"]}}
"""
    return ask(prompt)
