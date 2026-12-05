# 襷ログ 箱根カウントダウン自動投稿

毎日17時台に、箱根駅伝までの残り日数・注目校・画像をXに自動投稿します。

- 12/6〜12/24：出場校を1日1校紹介（`data/schools.json` の予定どおり）
- 12/25〜1/1：Grokが直近の箱根駅伝の話題を1つ選んで投稿
- 1/2以降：投稿しない

成績（前回順位など）は `data/schools.json` に書いた確認済みのデータだけを使います。
Grokが足すのは「最近の話題」の一言だけで、確かな情報がなければ何も足しません。

## 仕組み

1. GitHub Actions が毎日 17:13（日本時間）に起動
2. Grok API（X検索つき）でその大学の最近の話題を調べる
3. タスキの色で画像を作る
4. X API で画像付きで投稿

## 設定するもの（GitHub → Settings → Secrets and variables → Actions）

| 名前 | 中身 |
|---|---|
| `XAI_API_KEY` | console.x.ai で作ったAPIキー |
| `X_API_KEY` | X Developer Console のアプリの API Key |
| `X_API_SECRET` | 同 API Key Secret |
| `X_ACCESS_TOKEN` | 同 Access Token（襷ログのアカウントで発行） |
| `X_ACCESS_TOKEN_SECRET` | 同 Access Token Secret |

X のアプリは「Read and write」の権限にしてから Access Token を発行すること（先に発行すると読み取り専用になる）。

## テストのしかた

Actions →「箱根カウントダウン投稿」→ Run workflow
- 「テスト（投稿しない）」にチェック → 投稿せずに文章をログに出し、画像を Artifacts に保存
- 日付を入れると、その日の分を試せる

## 紹介校や色を変えるとき

`data/schools.json` を編集します。`color` が帯の色、`stripe` が内側のラインの色です。
