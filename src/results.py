"""襷ログ 大会結果の速報

data/races.json に書いた大会の当日、結果が出るころから GitHub Actions で何度か起動し、
Grok（Web検索つき）で結果を調べる。結果が確定していれば、上位の順位とタイムを1回だけXに投稿する。
まだ確定していなければ何もしないで終わり、次の起動でもう一度調べる。

環境変数:
  DRY_RUN=1        投稿せずに文章だけ作る（テスト用）
  NOW              時刻を指定してテスト（例 2027-01-02T14:00）
  RACE_ID          この大会だけを調べる（時刻の判定を飛ばす。テスト用）
  RESULTS_BUDGET_USD  速報に使ってよいGrokの月の上限（カウントダウンと合計した額。既定 7.5ドル）

使い方:
  python src/results.py          いまの時刻に調べるべき大会を処理する
  python src/results.py --check  races.json と results.yml の cron が合っているか確かめる
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).parent))
import grok  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
JST = dt.timezone(dt.timedelta(hours=9))
RACES_FILE = ROOT / "data/races.json"
POSTED_FILE = ROOT / "data/results_posted.json"
WORKFLOW = ROOT / ".github/workflows/results.yml"
# カウントダウンと合わせて月7.5ドル（約1,200円）まで。運用方針の上限を超えない
BUDGET_USD = float(os.environ.get("RESULTS_BUDGET_USD") or 7.5)
MEDALS = ["🥇", "🥈", "🥉", "4位", "5位"]


def weighted_len(text):
    """Xの文字数（日本語などは2、半角英数は1として数える）"""
    return sum(1 if ord(c) < 0x1100 else 2 for c in text)


def load_races():
    return json.loads(RACES_FILE.read_text(encoding="utf-8"))["races"]


def load_posted():
    return json.loads(POSTED_FILE.read_text()) if POSTED_FILE.exists() else {}


def at(date, hhmm):
    h, m = map(int, hhmm.split(":"))
    return dt.datetime.fromisoformat(date).replace(hour=h, minute=m, tzinfo=JST)


def due_races(now, races, posted):
    """いま調べるべき大会（当日・時間内・まだ投稿していない）"""
    return [r for r in races
            if not r.get("test_only") and r["id"] not in posted
            and at(r["date"], r["check_from"]) <= now <= at(r["date"], r["check_until"])]


# ---------- Grok で結果を調べる ----------

def prompt_for(race):
    jp = ("\n- 日本人の最上位選手（総合の上位に入っていなくても）を japanese_top に入れる（男女別の大会は男女それぞれ）"
          if race.get("japanese_top") else "")
    extra = f"\n- 追加で知りたいこと: {race['extra']}" if race.get("extra") else ""
    unit = "チーム（大学・高校・都道府県・企業）" if race["kind"] == "ekiden" else "選手"
    return f"""あなたは陸上長距離の情報を発信するXアカウント「襷ログ」の速報担当です。
今日 {race['date']} に行われた「{race['name']}」の結果をWeb検索で調べてください。

調べること:
- レースが終わって結果が出ているか（finished）
- 上位{race['top_n']}位の{unit}の名前・所属・記録{jp}{extra}
- 大会新記録・区間新記録・日本記録などがあれば notes に短く（各20文字以内）
- レース全体を表す一言を comment に（40文字以内、事実だけ）

ルール:
- 今日 {race['date']} の大会の結果だけを使う。前回大会や別の大会の結果と取り違えない
- 大会の公式サイト・主催の報道機関・大手の報道機関の記事だけを根拠にする
- 順位・名前・記録は、検索結果にはっきり書かれているものだけを使う。推測や創作は禁止
- 結果がまだ出ていない、または情報が食い違っていて確かでないときは finished を false にする
- 大会が中止・中断（途中で打ち切り）になったと公式や報道で発表されているときは、finished を false、cancelled を true にし、
  理由を cancel_reason に（30文字以内）、根拠の記事を sources に入れる
- 出力は次のJSONだけ。前置きやコードブロックは付けない
{{"finished": true, "cancelled": false, "cancel_reason": "", "results": [{{"rank": 1, "category": "男子／女子の区別がある大会だけ書く。なければ空文字", "name": "チーム名または選手名", "team": "マラソンの選手の所属（駅伝なら空文字）", "time": "2:05:31 の形"}}], "japanese_top": [{{"category": "", "rank": 0, "name": "", "team": "", "time": ""}}], "notes": ["大会新記録"], "comment": "", "sources": ["根拠にした記事のURL（2件以上、別々のサイト）"]}}
"""


def fetch_result(race):
    tools = [{"type": "web_search"}]
    return grok.ask(prompt_for(race), tools=tools, budget=BUDGET_USD, require_x_sources=False)


TIME_RE = re.compile(r"^\d{1,2}:\d{2}(:\d{2})?$")


def check_cancelled(res):
    """中止と判断してよいか（根拠のサイトが1つ以上ある）。よければ根拠のURLを返す"""
    if not res or res.get("cancelled") is not True:
        return None
    srcs = [u for u in (res.get("sources") or []) if isinstance(u, str) and u.startswith("http")]
    srcs += res.get("_citations") or []
    srcs = list(dict.fromkeys(srcs))[:6]  # お知らせが長くならないよう6件まで
    return srcs or None


def notify_cancelled(race, reason, srcs):
    """中止をGitHubのIssueで知らせる（Xには投稿しない）"""
    import requests
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (token and repo):
        return
    owner = repo.split("/")[0]
    body = (f"@{owner} {race['name']} は中止（または中断）と判断したので、この大会の速報は止めました。"
            f"Xには投稿していません。\n\n**理由**：{reason or '（記載なし）'}\n\n**根拠にした記事**\n"
            + "\n".join(srcs) + "\n\n間違いなら、data/results_posted.json からこの大会の行を消すと、確認を再開します。")
    r = requests.post(f"https://api.github.com/repos/{repo}/issues", timeout=30,
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                      json={"title": f"大会中止：{race['name']}", "body": body, "labels": ["速報"]})
    print("中止のお知らせ:", r.status_code, r.json().get("html_url", r.text[:200]))


def validate(race, res):
    """投稿してよい結果かどうか。だめなら理由を返す"""
    if not res:
        return "Grokから結果を受け取れなかった"
    if res.get("finished") is not True:
        return "まだ結果が確定していない"
    rows = [r for r in res.get("results") or [] if isinstance(r, dict)]
    rows = [r for r in rows if r.get("name") and TIME_RE.match(str(r.get("time", "")).strip())]
    if len(rows) < min(3, race["top_n"]):
        return f"順位と記録がそろっていない（{len(rows)}件）"
    srcs = [u for u in (res.get("sources") or []) if isinstance(u, str) and u.startswith("http")]
    srcs += res.get("_citations") or []
    domains = {urlparse(u).netloc.removeprefix("www.") for u in srcs}
    if len(domains) < 2:
        return f"根拠のサイトが2つ未満（{', '.join(domains) or 'なし'}）"
    res["results"] = rows
    res["sources"] = list(dict.fromkeys(srcs))[:6]
    return None


# ---------- 投稿文 ----------

def clean(s, limit=None):
    """URL（投稿料金が上がる）や改行を取り除く"""
    s = re.sub(r"https?://\S+", "", str(s or "")).replace("\n", " ").strip()
    if limit and len(s) > limit:
        s = s[:limit - 1] + "…"
    return s


def row_line(i, r, kind):
    mark = MEDALS[i] if i < len(MEDALS) else f"{i + 1}位"
    who = clean(r["name"], 16)
    if kind == "marathon" and r.get("team"):
        who += f"（{clean(r['team'], 12)}）"
    return f"{mark} {who} {clean(r['time'])}"


def build_text(race, res):
    head = f"🏁【速報】{race['name']}"
    body = []
    rows = res["results"]
    cats = list(dict.fromkeys(clean(r.get("category")) for r in rows))
    for cat in cats:
        group = [r for r in rows if clean(r.get("category")) == cat]
        group.sort(key=lambda r: int(r.get("rank") or 99))
        if cat:
            body.append(f"［{cat}］")
        for i, r in enumerate(group[:race["top_n"]]):
            body.append(row_line(i, r, race["kind"]))
    jts = res.get("japanese_top") or []
    if isinstance(jts, dict):
        jts = [jts]
    names = {clean(r["name"]) for r in rows}
    for jt in jts if race.get("japanese_top") else []:
        if not (isinstance(jt, dict) and jt.get("name") and TIME_RE.match(str(jt.get("time", "")))):
            continue
        if clean(jt["name"]) in names:
            continue
        cat = clean(jt.get("category"))
        rank = f"{jt['rank']}位 " if jt.get("rank") else ""
        body.append(f"🇯🇵{cat}日本人トップ {rank}{clean(jt['name'], 16)} {clean(jt['time'])}")
    notes = [clean(n, 20) for n in (res.get("notes") or []) if clean(n)]
    if notes:
        body.append("✨" + "／".join(notes[:2]))
    comment = clean(res.get("comment"), 40)
    # #襷ログ は付けない（Takaさん 2026-12-29）。大会のタグだけ
    tail = " ".join(t for t in race.get("tags", []) if t != "#襷ログ")

    def compose(b, c):
        return "\n".join([head] + b + ([c] if c else []) + [tail])

    text = compose(body, comment)
    # 280を超えたら、一言 → 記録の注記 → 3位 → 2位 の順に削る（日本人トップと1位は残す）
    if weighted_len(text) > 280:
        comment = ""
        text = compose(body, comment)
    for prefix in ("✨", "🥉", "🥈"):
        while weighted_len(text) > 280 and any(b.startswith(prefix) for b in body):
            i = max(i for i, b in enumerate(body) if b.startswith(prefix))
            body = body[:i] + body[i + 1:]
            text = compose(body, comment)
    return text


# ---------- リポスト・引用の候補 ----------

REPOST_WAIT = dt.timedelta(minutes=60)  # 速報から少し待つと、公式アカウントの結果報告が出そろう


def find_repost_candidates(race):
    """大会公式・主催・チーム公式などの結果報告ポストを、X検索で探す"""
    prompt = f"""あなたは陸上長距離の情報を発信するXアカウント「襷ログ」の編集者です。
今日 {race['date']} に行われた「{race['name']}」の結果について、
襷ログがリポスト（そのまま共有）または引用ポスト（一言を添えて共有）すると良いXの投稿をX検索で探してください。

選ぶ投稿:
- 大会公式アカウント、主催の報道機関、日本陸連、優勝・上位のチームや選手の公式アカウントの投稿
- 結果・記録・優勝の瞬間・選手のコメントなど、ファンが見たい内容
- 個人の感想、まとめアカウント、選手を傷つける内容、真偽が不確かな投稿は選ばない
- 最大5件。良いものがなければ空の配列

kind の決め方:
- "repost": 公式の結果発表など、そのまま共有すれば十分なもの
- "quote": 襷ログの一言を添えると良いもの。quote_text に添える一言（40文字以内、事実だけ、URLなし）
出力は次のJSONだけ。前置きやコードブロックは付けない
{{"candidates": [{{"url": "https://x.com/アカウント/status/数字", "account": "アカウント名", "kind": "repost", "why": "選んだ理由（30文字以内）", "quote_text": ""}}]}}
"""
    tools = [{"type": "x_search", "from_date": race["date"],
              "to_date": (dt.date.fromisoformat(race["date"]) + dt.timedelta(days=1)).isoformat()}]
    res = grok.ask(prompt, tools=tools, budget=BUDGET_USD, require_x_sources=False)
    cited = {_status_id(u) for u in res.get("_citations") or []} - {None}
    out = []
    for c in res.get("candidates") or []:
        if not isinstance(c, dict):
            continue
        sid = _status_id(c.get("url"))
        if not sid:
            continue
        if cited and sid not in cited:
            print("⚠ 検索結果に出てこないURLなので外します:", c.get("url"))
            continue
        out.append(c)
    return out[:5]


def _status_id(url):
    m = re.match(r"^https://(?:x|twitter)\.com/[^/]+/status/(\d+)", str(url or ""))
    return m.group(1) if m else None


def notify_reposts(race, cands, post_id):
    """候補をGitHubのIssueで知らせる（GitHubアプリに通知が届く）"""
    import requests
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (token and repo and cands):
        return
    owner = repo.split("/")[0]
    lines = []
    for c in cands:
        if c.get("kind") == "quote":
            lines.append(f"- 💬 **引用** {c.get('account', '')}：{c.get('why', '')}\n  {c['url']}\n"
                         f"  添える一言の案：{clean(c.get('quote_text'), 40) or '（なし）'}")
        else:
            lines.append(f"- 🔁 **リポスト** {c.get('account', '')}：{c.get('why', '')}\n  {c['url']}")
    mine = f"\n\n**襷ログの速報**\nhttps://x.com/i/web/status/{post_id}" if post_id else ""
    body = (f"@{owner} {race['name']} のリポスト・引用の候補です。"
            "済んだらこのIssueを閉じてください。\n\n" + "\n".join(lines) + mine)
    r = requests.post(f"https://api.github.com/repos/{repo}/issues", timeout=30,
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                      json={"title": f"{race['name']}：リポスト・引用候補", "body": body,
                            "labels": ["リポスト候補"]})
    print("リポスト候補のお知らせ:", r.status_code, r.json().get("html_url", r.text[:200]))


def repost_due(now, races, posted):
    """速報済みで、まだ候補を探していない大会（速報から60分たったか、時間帯の終わりが近い）"""
    out = []
    for r in races:
        p = posted.get(r["id"])
        if not p or not p.get("post_id") or p.get("reposts_done"):
            continue
        end = at(r["date"], r["check_until"])
        if now.date() != end.date() or now > end + dt.timedelta(minutes=30):
            continue
        if now >= dt.datetime.fromisoformat(p["at"]) + REPOST_WAIT or now >= end - dt.timedelta(minutes=20):
            out.append(r)
    return out


def do_reposts(race, posted, dry):
    print(f"===== {race['name']} のリポスト・引用候補を探します")
    cands = find_repost_candidates(race)
    for c in cands:
        print(f"  [{c.get('kind')}] {c.get('url')} {c.get('why', '')} {c.get('quote_text', '')}")
    if not cands:
        print("  候補は見つかりませんでした")
    if dry:
        return
    pid = posted[race["id"]].get("post_id")
    notify_reposts(race, cands, pid)
    posted[race["id"]]["reposts_done"] = True
    POSTED_FILE.write_text(json.dumps(posted, indent=1, ensure_ascii=False))


# ---------- 実行 ----------

def notify_sources(race, res, post_id):
    """投稿の根拠をGitHubのIssueに残す（あとで確認・訂正しやすいように）"""
    import requests
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (token and repo):
        return
    owner = repo.split("/")[0]
    where = f"https://x.com/i/web/status/{post_id}" if post_id else "（テストのため投稿していません）"
    body = (f"@{owner} {race['name']} の速報を出しました。内容が正しいか確認してください。\n\n"
            f"**襷ログの投稿**\n{where}\n\n**根拠にした記事**\n" + "\n".join(res["sources"]) + "\n\n"
            "間違いがあれば、Xで投稿を消してからこのIssueにコメントしてください。")
    r = requests.post(f"https://api.github.com/repos/{repo}/issues", timeout=30,
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                      json={"title": f"速報の確認：{race['name']}", "body": body, "labels": ["速報"]})
    print("確認用Issue:", r.status_code, r.json().get("html_url", r.text[:200]))


def run():
    now = (dt.datetime.fromisoformat(os.environ["NOW"]).replace(tzinfo=JST)
           if os.environ.get("NOW") else dt.datetime.now(JST))
    races, posted = load_races(), load_posted()
    dry = os.environ.get("DRY_RUN") == "1"
    if os.environ.get("RACE_ID"):
        targets = [r for r in races if r["id"] == os.environ["RACE_ID"]]
        if not targets:
            sys.exit(f"RACE_ID {os.environ['RACE_ID']} は races.json にありません")
    else:
        targets = due_races(now, races, posted)
        for race in repost_due(now, races, posted):
            do_reposts(race, posted, dry)
    if not targets:
        print(f"{now:%m/%d %H:%M} に速報する大会はありません")
        return
    for race in targets:
        if race["id"] in posted and not dry:
            print(f"{race['name']} はもう速報済みです")
            continue
        print(f"===== {race['name']} の結果を調べます")
        res = fetch_result(race)
        csrcs = check_cancelled(res)
        if csrcs:
            reason = clean(res.get("cancel_reason"), 30)
            print(f"→ 中止と判断しました：{reason}。この大会の確認を止めます（Xには投稿しません）")
            print("根拠:", *csrcs, sep="\n  ")
            if dry:
                print("DRY_RUN のため記録とお知らせはしません")
                continue
            posted[race["id"]] = {"cancelled": True, "reason": reason, "reposts_done": True,
                                  "at": now.isoformat(timespec="minutes")}
            POSTED_FILE.write_text(json.dumps(posted, indent=1, ensure_ascii=False))
            notify_cancelled(race, reason, csrcs)
            continue
        why = validate(race, res)
        if why:
            print(f"→ 今回は投稿しません：{why}。次の起動でもう一度調べます")
            print("Grokの返答:", json.dumps(res, ensure_ascii=False)[:800])
            continue
        text = build_text(race, res)
        print("----- 投稿文 -----")
        print(text)
        print(f"----- 文字数 {weighted_len(text)}/280 -----")
        print("根拠:", *res["sources"], sep="\n  ")
        if dry:
            print("DRY_RUN のため下書きも作りません")
            if os.environ.get("RACE_ID") and os.environ.get("TEST_REPOSTS") == "1":
                do_reposts(race, {race["id"]: {}}, dry)
            continue
        # すぐには投稿しない。下書きにして、Takaさんの確認を待つ（投稿は publish.py）
        import drafts
        draft_id = f"results-{race['id']}"
        drafts.save(draft_id, "results", text, None, meta={"race_id": race["id"], "name": race["name"],
                                                         "sources": res["sources"]})
        posted[race["id"]] = {"draft": draft_id, "at": now.isoformat(timespec="minutes")}
        POSTED_FILE.write_text(json.dumps(posted, indent=1, ensure_ascii=False))


def record_published(race_id, post_id, sources):
    """下書きが投稿されたあとに呼ぶ（publish.py から）。リポスト候補探しはこの時刻から60分後"""
    race = next(r for r in load_races() if r["id"] == race_id)
    posted = load_posted()
    posted[race_id] = {"post_id": post_id, "at": dt.datetime.now(JST).isoformat(timespec="minutes")}
    POSTED_FILE.write_text(json.dumps(posted, indent=1, ensure_ascii=False))
    notify_sources(race, {"sources": sources}, post_id)


def check():
    """races.json の各大会の時間帯に、results.yml の cron が動くか確かめる"""
    crons = re.findall(r'cron:\s*"([^"]+)"', WORKFLOW.read_text(encoding="utf-8"))
    ok = True
    for r in load_races():
        if r.get("test_only"):
            continue
        start, end = at(r["date"], r["check_from"]), at(r["date"], r["check_until"])
        hits = 0
        t = start
        while t <= end:
            u = t.astimezone(dt.timezone.utc)
            for c in crons:
                mi, h, dom, mon, _ = c.split()
                if (_match(mi, u.minute) and _match(h, u.hour)
                        and _match(dom, u.day) and _match(mon, u.month)):
                    hits += 1
            t += dt.timedelta(minutes=1)
        mark = "OK" if hits >= 3 else "NG"
        ok &= hits >= 3
        print(f"{mark} {r['date']} {r['name']}: {r['check_from']}〜{r['check_until']} に {hits} 回起動")
    for r in load_races():
        if at(r["date"], r["check_from"]) >= at(r["date"], r["check_until"]):
            ok = False
            print("NG 時間の順番がおかしい:", r["id"])
    if not ok:
        sys.exit(1)


def _match(field, v):
    for part in field.split(","):
        if part == "*":
            return True
        step = 1
        if "/" in part:
            part, s = part.split("/")
            step = int(s)
        if part == "*":
            lo, hi = 0, 59
        elif "-" in part:
            lo, hi = map(int, part.split("-"))
        else:
            lo = hi = int(part)
        if lo <= v <= hi and (v - lo) % step == 0:
            return True
    return False


if __name__ == "__main__":
    check() if "--check" in sys.argv else run()
