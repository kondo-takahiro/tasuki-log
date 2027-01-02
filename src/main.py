"""襷ログ 箱根カウントダウン自動投稿

環境変数:
  DRY_RUN=1      下書きも作らずに文章と画像だけ作る（テスト用）
  ふだんは投稿せず、data/drafts/ に下書きを作る。投稿は確認のあと src/publish.py で行う
  TARGET_DATE    日付を指定してテスト（例 2026-12-10）
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import grok  # noqa: E402
import image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
JST = dt.timezone(dt.timedelta(hours=9))
COURSE_LINE = "1/2往路・1/3復路、大手町〜芦ノ湖の往復217.1km"


def weighted_len(text):
    """Xの文字数（日本語などは2、半角英数は1として数える）"""
    return sum(1 if ord(c) < 0x1100 else 2 for c in text)


def build_text(days, head, stats, topic, tags=()):
    lines = [f"⏳箱根駅伝まであと{days}日", head]
    if stats:
        lines.append("／".join(stats))
    # 話題の大学名などのハッシュタグを足す（その大学のファンが検索で見つけられるように。2026-12-27〜試す）
    # #襷ログ は付けない（Takaさん 2026-12-29）
    tail = " ".join(["#箱根駅伝"] + [t for t in tags if t not in ("#襷ログ", "#箱根駅伝")])
    if topic:
        while topic and weighted_len("\n".join(lines + [topic, tail])) > 280:
            topic = topic[:-2] + "…" if len(topic) > 2 else ""
        if topic:
            lines.append(topic)
    lines.append(tail)
    return "\n".join(lines)


def main():
    today = (dt.date.fromisoformat(os.environ["TARGET_DATE"])
             if os.environ.get("TARGET_DATE") else dt.datetime.now(JST).date())
    data = json.loads((ROOT / "data/schools.json").read_text(encoding="utf-8"))
    days = (dt.date.fromisoformat(data["race_date"]) - today).days
    if days <= 0:
        print("箱根駅伝当日以降なので投稿しません")
        return

    posted_file = ROOT / "data/posted.json"
    posted = json.loads(posted_file.read_text()) if posted_file.exists() else []
    dry = os.environ.get("DRY_RUN") == "1"
    if not dry and os.environ.get("MEDIA_TEST") != "1" and today.isoformat() in posted:
        print(f"{today} はすでに投稿済みなので、何もしません")
        return
    import drafts
    draft_id = f"countdown-{today.isoformat()}"
    if not dry and os.environ.get("MEDIA_TEST") != "1" and drafts.exists(draft_id):
        print(f"{today} の下書きはもう作ってあるので、何もしません（{drafts.load(draft_id)['status']}）")
        return
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and dt.datetime.now(JST).hour < 16:
        print("予定より大幅に遅れて動いたため、今回は投稿しません")
        return

    entry = next((e for e in data["schedule"] if e["date"] == today.isoformat()), None)
    topic = next((e for e in data.get("topics", []) if e["date"] == today.isoformat()), None)
    if not entry and topic:
        # 学校紹介が終わった日は、確かめた事実で作った話題を使う（Grokは使わない）
        g = {}
        text = build_text(days, f"今日の話題：{topic['title']}", topic["stats"], topic.get("catch", ""),
                          topic.get("tags", []))
        img = image.make(days, topic["title"], topic["stats"], topic.get("catch", ""), "countdown.png",
                         color=topic.get("color", "#C81E2D"), stripe=topic.get("stripe", "#FFFFFF"),
                         label="今日の話題")
    elif entry:
        g = grok.school_topic(entry["school"], entry["stats"])
        catch = entry.get("catch") or g.get("catch", "")
        text = build_text(days, f"今日の注目：{entry['school']}", entry["stats"], g.get("topic", ""))
        img = image.make(days, entry["school"], entry["stats"], catch, "countdown.png",
                         color=entry["color"], stripe=entry.get("stripe", "#FFFFFF"))
    else:
        g = grok.general_topic(days)
        if g.get("topic"):
            title = g.get("title") or "箱根駅伝"
            text = build_text(days, f"今日の話題：{title}", [], g["topic"])
            img = image.make(days, title, [], g.get("catch", ""), "countdown.png",
                             color="#C81E2D", label="今日の話題")
        else:
            # 根拠つきの話題が見つからない日は、中身のない「今日の話題：箱根駅伝」にせず、
            # 大会の基本情報（毎年変わらない確認済みの事実）を入れる
            print("根拠つきの話題がないため、大会の基本情報で作ります")
            text = build_text(days, COURSE_LINE, [], "")
            img = image.make(days, "大手町〜芦ノ湖", ["往復217.1km", "1/2往路・1/3復路"], "",
                             "countdown.png", color="#C81E2D", label="コース")

    print("----- 投稿文 -----")
    print(text)
    print(f"----- 文字数 {weighted_len(text)}/280 -----")

    if os.environ.get("MEDIA_TEST") == "1":
        import x_post
        ok = x_post.media_test(img)
        print("→ 画像は投稿できます" if ok else "→ 画像はまだ投稿できません")
        return
    if dry:
        print("DRY_RUN のため下書きも作りません。画像:", img)
        return
    # すぐには投稿しない。下書きにして、Takaさんの確認を待つ（投稿は publish.py）
    name = entry["school"] if entry else (topic["title"] if topic else (g.get("title") or "箱根駅伝"))
    drafts.save(draft_id, "countdown", text, img, meta={
        "date": today.isoformat(), "name": name,
        "sources": g.get("sources") if g.get("topic") else [],
    })


if __name__ == "__main__":
    main()
