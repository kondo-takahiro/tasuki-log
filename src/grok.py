"""Grok API（X検索つき）で、その日の一言を作る"""
import datetime as dt
import json
import os
import re

import requests

API_URL = "https://api.x.ai/v1/responses"

RULES = """
ルール:
- X検索で見つかった、直近14日以内の公式アカウントや報道機関の投稿だけを根拠にする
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


def ask(prompt):
    key = os.environ.get("XAI_API_KEY")
    if not key:
        return {}
    today = dt.date.today()
    body = {
        "model": os.environ.get("GROK_MODEL", "grok-4.3"),
        "input": [{"role": "user", "content": prompt}],
        "tools": [{
            "type": "x_search",
            "from_date": (today - dt.timedelta(days=14)).isoformat(),
            "to_date": (today + dt.timedelta(days=1)).isoformat(),
        }],
    }
    r = requests.post(API_URL, json=body, timeout=180,
                      headers={"Authorization": f"Bearer {key}"})
    r.raise_for_status()
    data = r.json()
    usage = (data.get("usage") or {}).get("server_side_tool_usage_details")
    if usage:
        print("X検索の使用量:", usage)
    return _parse_json(_extract_text(data))


def school_topic(school, stats):
    prompt = f"""あなたは箱根駅伝の情報を発信するXアカウント「襷ログ」の編集者です。
第103回箱根駅伝（2027年1月2日・3日）に出場する「{school}」陸上競技部（長距離・駅伝）について、
X検索で直近の話題を調べ、カウントダウン投稿に添える文章を作ってください。
すでに分かっている成績: {"／".join(stats)}（これは繰り返さない）
{RULES}
{{"catch": "画像に入れる短い見出し（18文字以内）", "topic": "投稿本文に入れる1〜2文（60文字以内）"}}
"""
    return ask(prompt)


def general_topic(days):
    prompt = f"""あなたは箱根駅伝の情報を発信するXアカウント「襷ログ」の編集者です。
第103回箱根駅伝（2027年1月2日・3日）まであと{days}日です。
X検索で直近の箱根駅伝の話題（区間エントリー、注目選手、優勝争いなど）を1つ選び、カウントダウン投稿用の文章を作ってください。
{RULES}
{{"title": "話題の見出し（10文字以内）", "catch": "画像に入れる短い一言（18文字以内）", "topic": "投稿本文に入れる1〜2文（70文字以内）"}}
"""
    return ask(prompt)
