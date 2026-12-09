"""投稿の下書き（Takaさんが確認してOKを出してから投稿する）

下書きは data/drafts/<ID>.json（と画像 <ID>.png）に保存し、GitHubに残す。
Claudeのスケジュールタスクが下書きを見つけてTakaさんに通知し、OKなら「下書きを投稿」ワークフローで投稿する。

ID の形:
  countdown-2026-12-10     箱根カウントダウン
  results-hakone-ouro-2027 大会結果の速報
"""
import datetime as dt
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "data/drafts"
JST = dt.timezone(dt.timedelta(hours=9))


def path(draft_id):
    return DIR / f"{draft_id}.json"


def exists(draft_id):
    return path(draft_id).exists()


def load(draft_id):
    return json.loads(path(draft_id).read_text(encoding="utf-8"))


def save(draft_id, kind, text, image=None, meta=None):
    """下書きを保存する。画像は data/drafts/<ID>.png にコピーする"""
    DIR.mkdir(parents=True, exist_ok=True)
    img_rel = None
    if image and Path(image).exists():
        dst = DIR / f"{draft_id}.png"
        shutil.copyfile(image, dst)
        img_rel = str(dst.relative_to(ROOT))
    d = {"id": draft_id, "kind": kind, "status": "pending", "text": text, "image": img_rel,
         "created_at": dt.datetime.now(JST).isoformat(timespec="minutes"), "meta": meta or {}}
    path(draft_id).write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"下書きを保存しました: {path(draft_id).relative_to(ROOT)}（Takaさんの確認待ち）")
    return d


def mark(draft_id, **fields):
    d = load(draft_id)
    d.update(fields)
    path(draft_id).write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")
    return d
