"""X API v2 で画像付き投稿"""
import os

from requests_oauthlib import OAuth1Session


def _session():
    return OAuth1Session(
        os.environ["X_API_KEY"],
        client_secret=os.environ["X_API_SECRET"],
        resource_owner_key=os.environ["X_ACCESS_TOKEN"],
        resource_owner_secret=os.environ["X_ACCESS_TOKEN_SECRET"],
    )


def post(text, image_path=None):
    s = _session()
    body = {"text": text}
    if image_path:
        with open(image_path, "rb") as f:
            r = s.post("https://api.x.com/2/media/upload",
                       files={"media": f}, data={"media_category": "tweet_image"})
        if r.status_code >= 300:
            raise RuntimeError(f"画像アップロード失敗 {r.status_code}: {r.text}")
        body["media"] = {"media_ids": [r.json()["data"]["id"]]}
    r = s.post("https://api.x.com/2/tweets", json=body)
    if r.status_code >= 300:
        raise RuntimeError(f"投稿失敗 {r.status_code}: {r.text}")
    return r.json()["data"]["id"]
