"""記事で確かめた大会結果から、速報の下書きをすぐ作る（Grokを使わないので費用がかからない）

Claudeのスケジュールタスクが、公式の記録や大手メディアの記事で確定した結果を見つけたときに使う。
できた下書きをプッシュしたあと、「下書きを投稿」ワークフローで投稿する。

使い方:
  python src/quick_result.py <大会id> <結果のJSONファイル> [--dry-run]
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


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    race_id, res = args[0], json.loads(Path(args[1]).read_text(encoding="utf-8"))
    race = next((r for r in results.load_races() if r["id"] == race_id), None)
    if not race:
        sys.exit(f"{race_id} は races.json にありません")
    draft_id = f"results-{race_id}"
    posted = results.load_posted()
    if not dry:
        if dt.datetime.now(results.JST).date().isoformat() != race["date"]:
            sys.exit(f"{race['name']} は今日の大会ではありません（{race['date']}）")
        if race_id in posted or drafts.exists(draft_id):
            sys.exit(f"{race['name']} はもう下書きか投稿があります。今ある下書きを使ってください")
    if res.get("finished") is not True:
        sys.exit("finished が true ではありません")
    rows = [r for r in res.get("results") or []
            if r.get("name") and results.TIME_RE.match(str(r.get("time", "")).strip())]
    cats = {r.get("category") or "" for r in rows}
    short = [c or "総合" for c in cats if sum((r.get("category") or "") == c for r in rows) < race["top_n"]]
    if not rows or short:
        sys.exit(f"上位{race['top_n']}位までの名前と記録がそろっていません（{'、'.join(short) or '0件'}）")
    sources = [u for u in res.get("sources") or [] if str(u).startswith("http")]
    if not sources:
        sys.exit("根拠の記事のURL（sources）がありません")
    res["results"] = rows
    text = results.build_text(race, res)
    print(text)
    print(f"----- 文字数 {results.weighted_len(text)}/280 -----")
    if results.weighted_len(text) > 280:
        sys.exit("本文が長すぎます")
    if dry:
        return
    drafts.save(draft_id, "results", text, None,
                meta={"race_id": race_id, "name": race["name"], "sources": sources})
    posted[race_id] = {"draft": draft_id, "at": dt.datetime.now(results.JST).isoformat(timespec="minutes")}
    results.POSTED_FILE.write_text(json.dumps(posted, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
