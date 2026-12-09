"""下書きを投稿する（Takaさんの確認がOKのあとに、Claude または手動で「下書きを投稿」ワークフローから動かす）

環境変数:
  DRAFT_ID   投稿する下書き（例 countdown-2026-12-10、results-hakone-ouro-2027）
  TEXT       本文を直して投稿するときの新しい本文（改行は \\n。空欄なら下書きのまま）
  DRY_RUN=1  投稿せずに内容だけ表示する
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import drafts  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
JST = dt.timezone(dt.timedelta(hours=9))


def weighted_len(text):
    return sum(1 if ord(c) < 0x1100 else 2 for c in text)


def main():
    draft_id = os.environ.get("DRAFT_ID", "").strip()
    if not draft_id or not drafts.exists(draft_id):
        sys.exit(f"下書き {draft_id!r} が見つかりません")
    d = drafts.load(draft_id)
    if d["status"] == "published":
        print(f"{draft_id} はもう投稿済みです: https://x.com/i/web/status/{d.get('post_id')}")
        return
    text = (os.environ.get("TEXT") or "").replace("\\n", "\n").strip() or d["text"]
    if re.search(r"https?://", text):
        sys.exit("本文にURLが入っています。URL入りの投稿は料金が約13倍になるので、URLを消してください")
    if weighted_len(text) > 280:
        sys.exit(f"本文が長すぎます（{weighted_len(text)}/280）")
    img = str(ROOT / d["image"]) if d.get("image") else None

    print("----- 投稿文 -----")
    print(text)
    print(f"----- 文字数 {weighted_len(text)}/280 ／ 画像 {'あり' if img else 'なし'} -----")
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN のため投稿しません")
        return

    import x_post
    pid = x_post.post(text, img)
    print("投稿しました: https://x.com/i/web/status/" + pid)
    drafts.mark(draft_id, status="published", post_id=pid, text=text,
                published_at=dt.datetime.now(JST).isoformat(timespec="minutes"))

    meta = d.get("meta") or {}
    if d["kind"] == "countdown":
        posted_file = ROOT / "data/posted.json"
        posted = json.loads(posted_file.read_text()) if posted_file.exists() else []
        if meta.get("date") and meta["date"] not in posted:
            posted.append(meta["date"])
            posted_file.write_text(json.dumps(posted, indent=1))
        if meta.get("sources"):
            import notify
            date = dt.date.fromisoformat(meta["date"])
            notify.repost_reminder(f"{date.month}/{date.day} {meta.get('name', '')}：リポスト候補",
                                   meta["sources"], pid)
    elif d["kind"] == "results":
        import results
        results.record_published(meta["race_id"], pid, meta.get("sources") or [])
        # 大会の時間帯の終わりが近い（または過ぎた）ときは、リポスト候補をこの場で探す
        race = next(r for r in results.load_races() if r["id"] == meta["race_id"])
        end = results.at(race["date"], race["check_until"])
        if dt.datetime.now(JST) >= end - dt.timedelta(minutes=60):
            results.do_reposts(race, results.load_posted(), False)


if __name__ == "__main__":
    main()
