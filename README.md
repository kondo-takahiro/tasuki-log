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
| `X_CLIENT_ID` | X Developer Console の「OAuth 2.0 キー」のクライアントID |
| `X_CLIENT_SECRET` | 同 クライアントシークレット |
| `X_REFRESH_TOKEN` | 同「アクセストークン」→「生成」で出るリフレッシュトークン（襷ログのアカウントで） |

2026年12月1日以降に作ったXアプリは OAuth 1.0a が使えないため、OAuth 2.0 を使っています。
Xのリフレッシュトークンは使うたびに新しくなるので、最新のものを暗号化して `data/x_token.enc` に自動で保存しています（鍵はクライアントシークレットから作るので、公開リポジトリでも読めません）。
トークンが切れたら、もう一度「生成」して `X_REFRESH_TOKEN` を入れ直せば復旧します。

## テストのしかた

Actions →「箱根カウントダウン投稿」→ Run workflow
- 「テスト（投稿しない）」にチェック → 投稿せずに文章をログに出し、画像を Artifacts に保存
- 日付を入れると、その日の分を試せる

## 紹介校や色を変えるとき

`data/schools.json` を編集します。`color` が帯の色、`stripe` が内側のラインの色です。

---

# 大会結果の速報

`data/races.json` に書いた大会の当日、結果が出るころから15分おきに起動し、結果が確定していれば上位3位までの順位とタイムを1回だけXに投稿します（マラソンは日本人トップも）。

## 仕組み

1. GitHub Actions（`.github/workflows/results.yml`）が大会の日だけ15分おきに起動
2. Grok API（Web検索つき）で結果を調べる。次のどれかに当てはまれば投稿せず、15分後にもう一度調べる
   - レースがまだ終わっていない、または結果が食い違っている
   - 順位と記録が3件そろわない
   - 根拠の記事が2つ以上の別々のサイトにない
3. 結果がそろったら、URLなしの文章で投稿する（XのAPIはURL入りの投稿が約13倍高いため）
4. 根拠にした記事をGitHubのIssue（ラベル「速報」）に残す。内容が正しいか確認する
5. 速報の約60分後に、X検索で大会公式・主催・チーム公式などの結果報告ポストを探し、
   リポスト・引用の候補をGitHubのIssue（ラベル「リポスト候補」）で知らせる。引用には添える一言の案も付く。
   リポスト・引用は自分で行い、済んだらIssueを閉じる

## 速報する大会（2026年12月8日に調べた日程）

| 日付 | 大会 |
|---|---|
| 12/20 | 全国高校駅伝（女子・男子） |
| 12/30 | 富士山女子駅伝 |
| 1/1 | ニューイヤー駅伝 |
| 1/2・1/3 | 箱根駅伝（往路・総合） |
| 1/17 | 全国都道府県対抗女子駅伝 |
| 1/24 | 全国都道府県対抗男子駅伝 |
| 1/31 | 大阪国際女子マラソン |
| 2/7 | 別府大分毎日マラソン |
| 2/28 | 大阪マラソン |
| 3/7 | 東京マラソン |
| 3/14 | 名古屋ウィメンズマラソン |

大会を足すときは `data/races.json` と `results.yml` の cron の両方に足し、`python src/results.py --check` で時間帯が合っているか確かめます。

## テストのしかた

Actions →「大会結果の速報」→ Run workflow
- 大会ID に `fukuoka-2026`（終わった福岡国際マラソン）を入れ、「テスト（投稿しない）」のまま実行 → 投稿文がログに出る
- 「リポスト候補の検索も試す」にチェックすると、候補もログに出る（X検索の費用がかかる）

## 費用の上限

Grokの利用額は `data/cost.json` に月ごとに記録しています。カウントダウンと速報を合わせて月7.5ドル（約1,200円）までです。上限に達したら、カウントダウンは一言なしで投稿し、速報はその月は出しません（変数 `RESULTS_BUDGET_USD` で変更可）。

---

# 時間どおりに動かす（cron-job.org）

GitHubの定期実行（schedule）は混むと数時間〜半日遅れることがあるため、外部の無料サービス cron-job.org から
決まった時刻にワークフローを起動する。GitHubの定期実行は予備として残してある（同じ日に二重投稿はしない）。

## 1. GitHubの合鍵（トークン）を作る

GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token
- Repository access: Only select repositories → `tasuki-log`
- Permissions → Repository permissions → **Actions: Read and write**（ほかは触らない）
- 期限は1年などにし、切れる前に作り直す

## 2. cron-job.org にジョブを作る（タイムゾーンは Asia/Tokyo）

共通の設定（ADVANCED）
- Request method: `POST`
- Headers: `Authorization: Bearer （トークン）` / `Accept: application/vnd.github+json` / `X-GitHub-Api-Version: 2022-11-28`
- 成功すると GitHub は `204` を返す

| ジョブ | URL | 時刻 | Request body |
|---|---|---|---|
| カウントダウン | `https://api.github.com/repos/kondo-takahiro/tasuki-log/actions/workflows/countdown.yml/dispatches` | 毎日 17:13 と 17:43 | `{"ref":"main","inputs":{"dry_run":"false"}}` |
| 速報 | `https://api.github.com/repos/kondo-takahiro/tasuki-log/actions/workflows/results.yml/dispatches` | 毎日 11:00〜18:59 の 7・22・37・52分 | `{"ref":"main","inputs":{"dry_run":"false"}}` |

- 速報のジョブは大会のない日も動くが、すぐ終わるだけで費用はかからない（Grokは大会の時間帯しか使わない）
- 最初は body の `"false"` を `"true"` にして「TEST RUN」し、Actions にテストの実行が出ることを確かめてから `"false"` に戻す
