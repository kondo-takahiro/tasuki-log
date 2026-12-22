"""data/ の変更を保存（commit・push）する。他の処理とぶつかったら、両方の変更を残して自動でやり直す。

使い方: python tools/save_data.py "コミットの説明"
やり直すのは保存だけ。Xへの投稿やGrokの呼び出しは繰り返さない。
"""
import json
import os
import subprocess
import sys
import time

TRIES = 5
WAIT = float(os.environ.get("SAVE_RETRY_WAIT", "5"))
MISSING = object()


def git(*args, check=True):
    r = subprocess.run(["git", *args], capture_output=True,
                       env={**os.environ, "GIT_EDITOR": "true"})
    if check and r.returncode:
        sys.exit(f"git {args[0]} に失敗: {r.stderr.decode(errors='replace')}")
    return r


def merge(base, theirs, mine, add=False):
    """3つを見比べて両方の変更を残す。同じ所が違う値になったら自分（後から動いた方）を使う。"""
    if mine == theirs or mine == base:
        return theirs
    if theirs == base or theirs is MISSING:
        return mine
    if mine is MISSING:
        return theirs
    if isinstance(mine, dict) and isinstance(theirs, dict):
        b = base if isinstance(base, dict) else {}
        out = {}
        for k in [*theirs, *(k for k in mine if k not in theirs)]:
            v = merge(b.get(k, MISSING), theirs.get(k, MISSING), mine.get(k, MISSING), add)
            if v is not MISSING:
                out[k] = v
        return out
    if isinstance(mine, list) and isinstance(theirs, list):
        b = base if isinstance(base, list) else []
        out = [x for x in theirs if x in mine or x not in b]
        out += [x for x in mine if x not in theirs and x not in b]
        return sorted(out) if all(isinstance(x, str) for x in out) else out
    if "published" in (mine, theirs):  # 投稿済みを「投稿待ち」に戻さない（二重投稿を防ぐ）
        return "published"
    if add and all(isinstance(x, (int, float)) for x in (mine, theirs)):
        b = base if isinstance(base, (int, float)) else 0
        return round(theirs + mine - b, 4)  # 料金は両方の分を足す
    return mine


def resolve(path):
    # rebase 中は 1=共通の元、2=先に保存された方、3=自分
    base, theirs, mine = (
        r.stdout if r.returncode == 0 else None
        for r in (git("show", f":{n}:{path}", check=False) for n in (1, 2, 3)))
    out = mine if mine is not None else theirs
    if path.endswith(".json") and mine is not None and theirs is not None:
        b = json.loads(base) if base else MISSING
        m = merge(b, json.loads(theirs), json.loads(mine), add=path == "data/cost.json")
        out = json.dumps(m, indent=1, ensure_ascii=False).encode()
    with open(path, "wb") as f:
        f.write(out)
    git("add", "--", path)
    print(f"ぶつかったので両方の変更をまとめました: {path}")


def main(message):
    os.chdir(git("rev-parse", "--show-toplevel").stdout.decode().strip())
    if not git("status", "--porcelain", "--", "data/").stdout:
        print("保存する変更はありません")
        return
    branch = git("rev-parse", "--abbrev-ref", "HEAD").stdout.decode().strip()
    git("config", "user.name", "tasuki-log-bot")
    git("config", "user.email", "actions@users.noreply.github.com")
    git("add", "--", "data/")
    git("commit", "-m", message)
    for i in range(1, TRIES + 1):
        r = git("push", "origin", f"HEAD:{branch}", check=False)
        if r.returncode == 0:
            print("保存しました")
            return
        print(f"保存できませんでした（{i}/{TRIES}回目）: {r.stderr.decode(errors='replace').strip()}")
        if i == TRIES:
            break
        time.sleep(WAIT * i)
        if git("fetch", "origin", branch, check=False).returncode:
            continue
        r = git("rebase", "--autostash", "FETCH_HEAD", check=False)
        while r.returncode:
            files = git("diff", "--name-only", "--diff-filter=U", "-z").stdout.decode().split("\0")[:-1]
            if not files:
                sys.exit(f"まとめられませんでした: {r.stderr.decode(errors='replace')}")
            for p in files:
                resolve(p)
            r = git("rebase", "--continue", check=False)
    sys.exit("保存に失敗しました")


if __name__ == "__main__":
    main(sys.argv[1])
