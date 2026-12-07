"""画像投稿用（media.write 付き）のリフレッシュトークンを取得する（PCで1回だけ実行）

準備: X Developer Console のアプリ設定で、Callback URI に
      http://127.0.0.1:8080/callback  を追加しておく
実行: python3 get_token.py
      → クライアントIDとシークレットを聞かれるので貼り付け
      → ブラウザが開くので、襷ログのアカウントで「許可」
      → 表示されたリフレッシュトークンを GitHub の X_REFRESH_TOKEN に上書き登録
"""
import base64, hashlib, http.server, json, os, secrets, urllib.parse, urllib.request, webbrowser, getpass

# GitHub Codespaces（スマホのブラウザ）で動かすときは、転送用のURLを使う
CS = os.environ.get("CODESPACE_NAME")
if CS:
    REDIRECT = f"https://{CS}-8080.{os.environ['GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN']}/callback"
    HOST = "0.0.0.0"
else:
    REDIRECT = "http://127.0.0.1:8080/callback"
    HOST = "127.0.0.1"
print("このURLを X Developer Console の Callback URI に追加してください:\n  " + REDIRECT)
input("追加できたら Enter を押してください ")
SCOPES = "tweet.read tweet.write users.read media.write offline.access"

cid = input("クライアントID: ").strip()
secret = getpass.getpass("クライアントシークレット（表示されません）: ").strip()
verifier = secrets.token_urlsafe(64)
challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
state = secrets.token_urlsafe(16)
url = "https://x.com/i/oauth2/authorize?" + urllib.parse.urlencode({
    "response_type": "code", "client_id": cid, "redirect_uri": REDIRECT, "scope": SCOPES,
    "state": state, "code_challenge": challenge, "code_challenge_method": "S256"})
result = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if q.get("state", [""])[0] != state or "code" not in q:
            self.send_response(400); self.end_headers(); self.wfile.write(b"NG"); return
        body = urllib.parse.urlencode({"grant_type": "authorization_code", "code": q["code"][0],
                                       "redirect_uri": REDIRECT, "code_verifier": verifier,
                                       "client_id": cid}).encode()
        req = urllib.request.Request("https://api.x.com/2/oauth2/token", data=body, headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": "Basic " + base64.b64encode(f"{cid}:{secret}".encode()).decode()})
        result.update(json.load(urllib.request.urlopen(req)))
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write("完了しました。この画面は閉じて大丈夫です。".encode())

    def log_message(self, *a):
        pass


print("\n次のURLを開いて、襷ログのアカウントで「許可」してください:\n" + url)
if not CS:
    webbrowser.open(url)
http.server.HTTPServer((HOST, 8080), H).handle_request()
print("\nスコープ:", result.get("scope"))
print("リフレッシュトークン（GitHub の X_REFRESH_TOKEN に登録）:\n" + result.get("refresh_token", "取得できませんでした: " + json.dumps(result)))
