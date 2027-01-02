"""X API v2 で画像付き投稿（OAuth 2.0 ユーザートークン）

X のリフレッシュトークンは使うたびに新しいものに変わるため、
最新のリフレッシュトークンを暗号化して data/x_token.enc に保存し、
ワークフローがリポジトリにコミットして次回に引き継ぐ。
暗号の鍵はクライアントシークレットから作るので、公開リポジトリでも中身は読めない。
"""
import base64
import hashlib
import json
import os
from pathlib import Path

import requests
from cryptography.fernet import Fernet, InvalidToken

ROOT = Path(__file__).resolve().parent.parent
TOKEN_FILE = ROOT / "data/x_token.enc"
TOKEN_URL = "https://api.x.com/2/oauth2/token"


def _fernet():
    secret = os.environ["X_CLIENT_SECRET"]
    key = hashlib.sha256(("tasuki-log:" + secret).encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def _seed_hash():
    return hashlib.sha256(os.environ.get("X_REFRESH_TOKEN", "").encode()).hexdigest()


def _load_refresh_token():
    """保存済みのトークンを使う。Secretsの X_REFRESH_TOKEN が新しく差し替えられていたらそちらを使う"""
    if TOKEN_FILE.exists():
        try:
            saved = json.loads(_fernet().decrypt(TOKEN_FILE.read_bytes()))
            if saved.get("seed") == _seed_hash():
                return saved["refresh_token"]
        except (InvalidToken, ValueError, KeyError):
            print("保存済みトークンを読めなかったので、Secretsの値を使います")
    return os.environ["X_REFRESH_TOKEN"]


def _save_refresh_token(token):
    data = json.dumps({"seed": _seed_hash(), "refresh_token": token}).encode()
    TOKEN_FILE.write_bytes(_fernet().encrypt(data))


def access_token():
    cid, secret = os.environ["X_CLIENT_ID"], os.environ["X_CLIENT_SECRET"]
    r = requests.post(TOKEN_URL, auth=(cid, secret), timeout=30, data={
        "grant_type": "refresh_token",
        "refresh_token": _load_refresh_token(),
        "client_id": cid,
    })
    if r.status_code >= 300:
        raise RuntimeError(
            f"トークン更新に失敗 {r.status_code}: {r.text}\n"
            "→ X Developer Console でアクセストークンを生成し直し、"
            "リフレッシュトークンを Secrets の X_REFRESH_TOKEN に入れ直してください")
    tok = r.json()
    if tok.get("refresh_token"):
        _save_refresh_token(tok["refresh_token"])  # 投稿が失敗しても新しいトークンは残す
    return tok["access_token"]


def media_test(image_path):
    """投稿はせず、トークン更新と画像アップロードだけ試す"""
    h = {"Authorization": f"Bearer {access_token()}"}
    with open(image_path, "rb") as f:
        r = requests.post("https://api.x.com/2/media/upload", headers=h, timeout=60,
                          files={"media": f}, data={"media_category": "tweet_image"})
    print("画像アップロードのテスト:", r.status_code, r.text[:300])
    return r.status_code < 300


def _upload_video(h, path):
    """動画（mp4）を分割アップロードして media_id を返す。失敗したら止める（文章だけにはしない）"""
    import time
    base = "https://api.x.com/2/media/upload"
    size = os.path.getsize(path)
    r = requests.post(base + "/initialize", headers=h, timeout=60, json={
        "media_type": "video/mp4", "total_bytes": size, "media_category": "tweet_video"})
    if r.status_code >= 300:
        raise RuntimeError(f"動画アップロード開始に失敗 {r.status_code}: {r.text}")
    mid = r.json()["data"]["id"]
    chunk = 4 * 1024 * 1024
    with open(path, "rb") as f:
        i = 0
        while True:
            part = f.read(chunk)
            if not part:
                break
            r = requests.post(f"{base}/{mid}/append", headers=h, timeout=120,
                              files={"media": ("part", part, "application/octet-stream")},
                              data={"segment_index": str(i)})
            if r.status_code >= 300:
                raise RuntimeError(f"動画アップロード（{i}番目）に失敗 {r.status_code}: {r.text}")
            i += 1
    r = requests.post(f"{base}/{mid}/finalize", headers=h, timeout=60)
    if r.status_code >= 300:
        raise RuntimeError(f"動画アップロードの完了処理に失敗 {r.status_code}: {r.text}")
    info = r.json().get("data", {}).get("processing_info")
    for _ in range(60):  # X側の動画処理が終わるまで待つ（最大およそ5分）
        if not info or info.get("state") == "succeeded":
            return mid
        if info.get("state") == "failed":
            raise RuntimeError(f"X側の動画処理に失敗: {info}")
        time.sleep(max(1, int(info.get("check_after_secs", 5))))
        r = requests.get(base, headers=h, timeout=30, params={"media_id": mid, "command": "STATUS"})
        if r.status_code >= 300:
            raise RuntimeError(f"動画処理の状態確認に失敗 {r.status_code}: {r.text}")
        info = r.json().get("data", {}).get("processing_info")
    raise RuntimeError("X側の動画処理が時間内に終わりませんでした")


def post(text, image_path=None, quote_id=None):
    h = {"Authorization": f"Bearer {access_token()}"}
    body = {"text": text}
    if quote_id:
        body["quote_tweet_id"] = str(quote_id)  # 引用投稿
    if image_path and str(image_path).lower().endswith(".mp4"):
        body["media"] = {"media_ids": [_upload_video(h, image_path)]}  # 動画
    elif image_path:
        with open(image_path, "rb") as f:
            r = requests.post("https://api.x.com/2/media/upload", headers=h, timeout=60,
                              files={"media": f}, data={"media_category": "tweet_image"})
        if r.status_code < 300:
            body["media"] = {"media_ids": [r.json()["data"]["id"]]}
        else:
            # 画像の権限（media.write）がないトークンでも、文章だけは投稿する
            print(f"⚠ 画像アップロード失敗 {r.status_code}: {r.text} → 文章だけ投稿します")
    r = requests.post("https://api.x.com/2/tweets", headers=h, json=body, timeout=30)
    if r.status_code >= 300:
        raise RuntimeError(f"投稿失敗 {r.status_code}: {r.text}")
    return r.json()["data"]["id"]
