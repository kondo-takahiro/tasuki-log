"""投稿のあと、根拠にしたポストをリポスト候補として知らせる（Notionのタスク、使えなければGitHubのIssue）"""
import os

import requests


def repost_reminder(title, sources, post_id):
    """NotionのToDoにタスクとして入れる。Notionが使えないときはGitHubのIssueで知らせる"""
    import notion_task
    if isinstance(sources, str):
        sources = [sources]
    if not sources:
        return
    items = [{"url": u, "kind": "repost", "why": "今日の投稿の根拠"} for u in sources]
    if notion_task.create_task(f"【襷ログ】{title}", items, post_id):
        return
    token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (token and repo):
        return
    owner = repo.split("/")[0]
    body = (f"@{owner} 今日の投稿の根拠にしたポストです。リポストしたら、このIssueを閉じてください。\n\n"
            "**リポストするポスト**\n" + "\n".join(sources) + "\n\n" +
            
            f"**襷ログの投稿**\nhttps://x.com/i/web/status/{post_id}\n")
    r = requests.post(f"https://api.github.com/repos/{repo}/issues", timeout=30,
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                      json={"title": title, "body": body, "labels": ["リポスト候補"]})
    print("リポストのお知らせ:", r.status_code, r.json().get("html_url", r.text[:200]))
