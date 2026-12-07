"""画像投稿用（media.write 付き）のリフレッシュトークンを取得する

スマホの GitHub Codespaces でも PC でも使える。入力はすべてブラウザの画面で行う。
  実行: python3 tools/get_token.py
  → 表示されたURLをブラウザで開き、画面の案内どおりに進める
"""
import base64
import hashlib
import html
import http.server
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request

CS = os.environ.get("CODESPACE_NAME")
if CS:
    BASE = f"https://{CS}-8080.{os.environ['GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN']}"
    HOST = "0.0.0.0"
else:
    BASE = "http://127.0.0.1:8080"
    HOST = "127.0.0.1"
REDIRECT = BASE + "/callback"
SCOPES = "tweet.read tweet.write users.read media.write offline.access"
S = {"verifier": secrets.token_urlsafe(64), "state": secrets.token_urlsafe(16)}
STYLE = ("<meta name=viewport content='width=device-width,initial-scale=1'>"
         "<style>body{font-family:sans-serif;padding:16px;line-height:1.6}"
         "input,textarea{width:100%;font-size:16px;padding:8px;box-sizing:border-box}"
         "button{font-size:18px;padding:10px 20px;margin-top:12px}"
         "code{background:#eee;padding:2px 4px;word-break:break-all}</style>")


def page(h, body):
    h.send_response(200)
    h.send_header("Content-Type", "text/html; charset=utf-8")
    h.end_headers()
    h.wfile.write((STYLE + body).encode())


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/":
            page(self, f"""<h2>襷ログ トークン取得</h2>
<p>① X Developer Console のアプリ設定で、Callback URI にこれを追加して保存：</p>
<textarea rows=3 readonly>{REDIRECT}</textarea>
<form method=post action=/start>
<p>② クライアントID</p><input name=cid autocomplete=off>
<p>③ クライアントシークレット</p><input name=secret type=password autocomplete=off>
<button>X で許可する →</button></form>
<p>※ 襷ログのアカウントでXにログインした状態で押してください</p>""")
        elif u.path == "/callback":
            q = urllib.parse.parse_qs(u.query)
            if q.get("state", [""])[0] != S["state"] or "code" not in q:
                return page(self, f"<p>エラー：{html.escape(u.query)}</p><a href=/>最初からやり直す</a>")
            body = urllib.parse.urlencode({
                "grant_type": "authorization_code", "code": q["code"][0],
                "redirect_uri": REDIRECT, "code_verifier": S["verifier"], "client_id": S["cid"]}).encode()
            auth = base64.b64encode(f"{S['cid']}:{S['secret']}".encode()).decode()
            req = urllib.request.Request("https://api.x.com/2/oauth2/token", data=body, headers={
                "Content-Type": "application/x-www-form-urlencoded", "Authorization": "Basic " + auth})
            try:
                tok = json.load(urllib.request.urlopen(req))
            except urllib.error.HTTPError as e:
                return page(self, f"<p>エラー：{html.escape(e.read().decode())}</p><a href=/>最初からやり直す</a>")
            ok = "media.write" in tok.get("scope", "")
            page(self, f"""<h2>取得できました</h2>
<p>スコープ：<code>{html.escape(tok.get('scope', ''))}</code>
{'' if ok else '<br><b>⚠ media.write が含まれていません</b>'}</p>
<p>このリフレッシュトークンを GitHub の Secrets <code>X_REFRESH_TOKEN</code> に上書き登録してください：</p>
<textarea rows=4 readonly onclick="this.select()">{html.escape(tok.get('refresh_token', ''))}</textarea>
<p>登録したら、Codespace は削除して大丈夫です。</p>""")
            print("トークンを取得しました。ブラウザの画面を確認してください。")
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        f = urllib.parse.parse_qs(self.rfile.read(n).decode())
        S["cid"] = f.get("cid", [""])[0].strip()
        S["secret"] = f.get("secret", [""])[0].strip()
        challenge = base64.urlsafe_b64encode(
            hashlib.sha256(S["verifier"].encode()).digest()).rstrip(b"=").decode()
        url = "https://x.com/i/oauth2/authorize?" + urllib.parse.urlencode({
            "response_type": "code", "client_id": S["cid"], "redirect_uri": REDIRECT,
            "scope": SCOPES, "state": S["state"], "code_challenge": challenge,
            "code_challenge_method": "S256"})
        self.send_response(302)
        self.send_header("Location", url)
        self.end_headers()

    def log_message(self, *a):
        pass


print("\nこのURLをブラウザで開いてください：\n  " + BASE + "/\n")
print("（終わったら Ctrl+C で止めます）")
http.server.ThreadingHTTPServer((HOST, 8080), H).serve_forever()
