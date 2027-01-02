"""記事で確かめた大会結果から、速報の下書きをすぐ作る（Grokを使わないので費用がかからない）

Claudeのスケジュールタスクが、公式の記録や大手メディアの記事で確定した結果を見つけたときに使う。
できた下書きをプッシュしたあと、「下書きを投稿」ワークフローで投稿する。

使い方:
  python src/quick_result.py <大会id> <結果のJSONファイル> [--winner] [--dry-run]
  --winner  優勝だけの速報（下書き flash-<大会id>）。3位までの速報（results-<大会id>）とは別に、先に1回だけ出す。
            タイムがまだ分からなければ time を空にしてよい
  JSON の形は results.py の Grok への指示と同じ:
  {"finished": true, "results": [{"rank": 1, "category": "", "name": "", "team": "", "time": "1:06:30"}],
   "japanese_top": [], "notes": [], "comment": "", "sources": ["根拠の記事のURL"]}
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import drafts  # noqa: E402
import results  # noqa: E402


def winner_text(race, rows):
    """優勝だけの速報の本文"""
    lines = [f"🏁【速報】{race['name']}"]
    for r in rows:
        cat, who = results.clean(r.get("category")), results.clean(r["name"], 20)
        if race["kind"] == "marathon" and r.get("team"):
            who += f"（{results.clean(r['team'], 12)}）"
        lines.append(f"🥇 {cat}優勝は {who}！" + (f" {results.clean(r['time'])}" if r.get("time") else ""))
    lines += ["3位までの結果は、このあとお伝えします", " ".join(t for t in race.get("tags", []) if t != "#襷ログ")]
    return "\n".join(lines)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    winner = "--winner" in sys.argv
    dry = "--dry-run" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    race_id, res = args[0], json.loads(Path(args[1]).read_text(encoding="utf-8"))
    race = next((r for r in results.load_races() if r["id"] == race_id), None)
    if not race:
        sys.exit(f"{race_id} は races.json にありません")
    draft_id = f"{'flash' if winner else 'results'}-{race_id}"
    posted = results.load_posted()
    if not dry:
        if dt.datetime.now(results.JST).date().isoformat() != race["date"]:
            sys.exit(f"{race['name']} は今日の大会ではありません（{race['date']}）")
        # 3位までの下書きや投稿がもうあれば、優勝だけの速報は出さない
        if race_id in posted or drafts.exists(f"results-{race_id}") or drafts.exists(draft_id):
            sys.exit(f"{race['name']} はもう下書きか投稿があります。今ある下書きを使ってください")
    if res.get("finished") is not True:
        sys.exit("finished が true ではありません")
    rows = [r for r in res.get("results") or [] if r.get("name")
            and (results.TIME_RE.match(str(r.get("time") or "").strip()) or (winner and not r.get("time")))]
    if winner:
        rows = [r for r in rows if str(r.get("rank")) == "1"]
        cats1 = [r.get("category") or "" for r in rows]
        if len(cats1) != len(set(cats1)):
            sys.exit("1位が2つ以上あります")
    cats = {r.get("category") or "" for r in rows}
    short = [c or "総合" for c in cats if sum((r.get("category") or "") == c for r in rows) < (1 if winner else race["top_n"])]
    if not rows or short:
        sys.exit(f"上位{1 if winner else race['top_n']}位までの名前と記録がそろっていません（{'、'.join(short) or '0件'}）")
    sources = [u for u in res.get("sources") or [] if str(u).startswith("http")]
    if not sources:
        sys.exit("根拠の記事のURL（sources）がありません")
    res["results"] = rows
    text = winner_text(race, rows) if winner else results.build_text(race, res)
    print(text)
    print(f"----- 文字数 {results.weighted_len(text)}/280 -----")
    if results.weighted_len(text) > 280:
        sys.exit("本文が長すぎます")
    if dry:
        return
    drafts.save(draft_id, "flash" if winner else "results", text, None,
                meta={"race_id": race_id, "name": race["name"], "sources": sources})
    if winner:
        return  # 3位までの速報を止めないよう、results_posted.json には書かない
    posted[race_id] = {"draft": draft_id, "at": dt.datetime.now(results.JST).isoformat(timespec="minutes")}
    results.POSTED_FILE.write_text(json.dumps(posted, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
