"""襷ログの投稿の反応を記録する（Grokは使わない。投稿もしない）

1日1回、自分の直近の投稿とフォロワー数を X API で読み、data/metrics.json に日付ごとに残す。
環境変数: COUNT  読む投稿の数（5〜100、ふだんは10。料金は読んだ件数で決まる）
python src/metrics.py --report [開始日 終了日]  保存済みの記録を表で出す（APIを使わない）

比べるときは「翌日値」（投稿の翌日以降で最初の記録）を使う。投稿からの時間をそろえるため。
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data/metrics.json"
JST = dt.timezone(dt.timedelta(hours=9))
KEYS = {"impression_count": "imp", "like_count": "like", "retweet_count": "rt",
        "reply_count": "reply", "quote_count": "quote", "bookmark_count": "bm"}


def load():
    if FILE.exists():
        return json.loads(FILE.read_text(encoding="utf-8"))
    return {"followers": {}, "posts": {}}


def draft_kinds():
    """下書きから投稿したものは、投稿IDで種類が分かる"""
    out = {}
    for f in (ROOT / "data/drafts").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        if d.get("post_id"):
            out[str(d["post_id"])] = d.get("kind")
    return out


def kind_of(post, drafts):
    if post["id"] in drafts:
        return {"countdown": "カウントダウン", "results": "速報", "flash": "優勝速報"}.get(drafts[post["id"]], drafts[post["id"]])
    if any(r["type"] == "replied_to" for r in post.get("referenced_tweets", [])):
        return "返信"
    if "箱根駅伝まであと" in post["text"]:
        return "カウントダウン"
    return "ニュースほか"


def fetch(count):
    import requests
    import x_post
    h = {"Authorization": f"Bearer {x_post.access_token()}"}

    def get(path, params):
        r = requests.get("https://api.x.com/2/" + path, headers=h, params=params, timeout=30)
        if r.status_code >= 300:
            raise RuntimeError(f"読み取り失敗 {path} {r.status_code}: {r.text[:500]}")
        return r.json()

    me = get("users/me", {"user.fields": "public_metrics"})["data"]
    posts = get(f"users/{me['id']}/tweets", {
        "max_results": max(5, min(100, count)), "exclude": "retweets",
        "tweet.fields": "created_at,public_metrics,referenced_tweets"}).get("data", [])
    return me, posts


def update(data, me, posts, today, drafts):
    data["followers"][today] = me["public_metrics"]["followers_count"]
    for p in posts:
        at = dt.datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")).astimezone(JST)
        e = data["posts"].setdefault(p["id"], {"hist": {}})
        e.update(at=at.isoformat(timespec="minutes"), kind=kind_of(p, drafts), text=p["text"])
        e["hist"][today] = {s: p["public_metrics"].get(k, 0) for k, s in KEYS.items()}


def next_day(e):
    """翌日値（投稿の1〜2日後の記録）。なければ None"""
    limit = (dt.date.fromisoformat(e["at"][:10]) + dt.timedelta(days=2)).isoformat()
    days = sorted(d for d in e["hist"] if e["at"][:10] < d <= limit)
    return e["hist"][days[0]] if days else None


def report(data, start="", end="9999"):
    rows = sorted(((e["at"], e) for e in data["posts"].values() if start <= e["at"][:10] <= end), key=lambda x: x[0])
    print("フォロワー:", {d: n for d, n in sorted(data["followers"].items()) if start <= d <= end})
    print("\n投稿日時 | 種類 | 最新(表示/いいね/RT/返信/引用/保存) | 翌日値の表示 | 書き出し")
    groups = {}
    for at, e in rows:
        m, n = e["hist"][max(e["hist"])], next_day(e)
        groups.setdefault(e["kind"], []).append((m, n))
        print(f"{at[:16]} | {e['kind']} | " + "/".join(str(m[k]) for k in KEYS.values()) +
              f" | {n['imp'] if n else '-'} | {e['text'].splitlines()[0][:40]}")
    print("\n種類 | 件数 | 平均表示(最新) | 平均いいね | 平均表示(翌日値)")
    for k, v in groups.items():
        nd = [n["imp"] for _, n in v if n]
        print(f"{k} | {len(v)} | {sum(m['imp'] for m, _ in v) / len(v):.0f} | "
              f"{sum(m['like'] for m, _ in v) / len(v):.1f} | {f'{sum(nd) / len(nd):.0f}' if nd else '-'}")


if __name__ == "__main__":
    if "--report" in sys.argv:
        report(load(), *sys.argv[sys.argv.index("--report") + 1:][:2])
    else:
        sys.path.insert(0, str(Path(__file__).parent))
        d = load()
        me, posts = fetch(int(os.environ.get("COUNT") or 10))
        update(d, me, posts, dt.datetime.now(JST).date().isoformat(), draft_kinds())
        FILE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{len(posts)}件の投稿を記録しました")
        report(d)
