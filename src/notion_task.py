"""リポスト・引用の候補を、NotionのToDoデータベースにタスクとして入れる

必要なもの:
  Secrets  NOTION_TOKEN   Notionのインテグレーション（内部）のトークン。
                          ToDoデータベースの「接続」にそのインテグレーションを追加しておく
  変数（任意） NOTION_DATA_SOURCE_ID / NOTION_ASSIGNEE_ID  既定はTakaさんのToDoと担当者
"""
import datetime as dt
import os

import requests

API = "https://api.notion.com/v1/pages"
VERSION = "2025-09-03"  # データソース（collection）を親にできる版
DEFAULT_DATA_SOURCE = "1d4fc349-35dc-8312-a557-876dc289cdc8"
DEFAULT_ASSIGNEE = "3c1d872b-594c-81da-93dd-0002bac15cc9"
JST = dt.timezone(dt.timedelta(hours=9))


def _text(s, link=None):
    t = {"type": "text", "text": {"content": s[:1900]}}
    if link:
        t["text"]["link"] = {"url": link}
    return t


def _para(*parts):
    return {"object": "block", "type": "paragraph", "paragraph": {"rich_text": list(parts)}}


def _todo(*parts):
    return {"object": "block", "type": "to_do", "to_do": {"rich_text": list(parts), "checked": False}}


def create_task(title, items, own_post_id=None, priority="中"):
    """items: [{"url", "kind": "repost"|"quote", "account", "why", "quote_text"}]
    成功したらNotionのページURLを返す。トークンがない・失敗したときは None"""
    token = os.environ.get("NOTION_TOKEN")
    if not (token and items):
        return None
    children = [_para(_text("済んだものにチェックを入れ、全部終わったらステータスを「完了」にしてください。"))]
    for it in items:
        label = "💬 引用" if it.get("kind") == "quote" else "🔁 リポスト"
        who = f" {it['account']}" if it.get("account") else ""
        why = f"：{it['why']}" if it.get("why") else ""
        children.append(_todo(_text(f"{label}{who}{why}　"), _text("ポストを開く", it["url"])))
        if it.get("kind") == "quote" and it.get("quote_text"):
            children.append(_para(_text(f"　添える一言の案：{it['quote_text']}")))
    if own_post_id:
        url = f"https://x.com/i/web/status/{own_post_id}"
        children.append(_para(_text("襷ログの投稿："), _text("開く", url)))
    today = dt.datetime.now(JST).date().isoformat()
    body = {
        "parent": {"type": "data_source_id",
                   "data_source_id": os.environ.get("NOTION_DATA_SOURCE_ID") or DEFAULT_DATA_SOURCE},
        "icon": {"type": "emoji", "emoji": "🔁"},
        "properties": {
            "タスク名": {"title": [_text(title)]},
            "ステータス": {"status": {"name": "次に対応"}},
            "優先度": {"select": {"name": priority}},
            "対応期限": {"date": {"start": today}},
            "担当者": {"people": [{"id": os.environ.get("NOTION_ASSIGNEE_ID") or DEFAULT_ASSIGNEE}]},
        },
        "children": children,
    }
    try:
        r = requests.post(API, json=body, timeout=30, headers={
            "Authorization": f"Bearer {token}", "Notion-Version": VERSION})
    except requests.RequestException as e:
        print("⚠ Notionにつながりませんでした:", e)
        return None
    if r.status_code == 400 and "担当者" in r.text:
        # 担当者を設定できないとき（インテグレーションの権限など）は、担当者なしで入れる
        body["properties"].pop("担当者")
        r = requests.post(API, json=body, timeout=30, headers={
            "Authorization": f"Bearer {token}", "Notion-Version": VERSION})
    if r.status_code >= 300:
        print(f"⚠ Notionのタスク作成に失敗 {r.status_code}: {r.text[:300]}\n"
              "→ ToDoデータベースの「接続」にインテグレーションが入っているか確認してください")
        return None
    url = r.json().get("url")
    print("Notionにタスクを入れました:", url)
    return url
