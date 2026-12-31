# SNS連携マニュアル

（2026年12月時点の各社の画面と規約で確かめた内容。画面の名前はよく変わるので、見つからないときは似た名前を探してください）

**画面で選ぶものは [`choices.md`](choices.md) に全部決めてあります。** 迷ったらそちらを見てください。

**わからなくなったら、秘密情報のない画面の写真を AI に送ってください。** ただしトークン・シークレット・ログイン・確認コードの画面は撮らず、秘密情報を除いた表示文だけを伝えてください。 その前に、写してはいけない合い鍵の例を [`choices.md`](choices.md) の「わからなくなったら」で確かめてください。

## 0. はじめに：共通の考え方

- **秘密の情報は GitHub の Secrets にだけ登録する。** リポジトリの Settings → Secrets and variables → Actions → New repository secret。コードやメモ帳アプリに残さない
- **SNS は1つずつつなぐ。** Instagram を先に動かし、毎日投稿が安定してから他を足す
- **つないだら、まず「投稿しない接続テスト」を動かす。** `check.yml`。「アカウント: ◯◯」と出れば成功
- **Secrets が無い SNS は何もしない作りにする。** 登録した SNS にだけ投稿されるので、途中まで設定した状態でも壊れない
- **期限のあるトークン一覧（カレンダーに入れておく）**
  - Instagram: 新しい方式は設定の画面に出る期限。`IG` で始まる前の方式は60日
  - Threads の長期トークン: 60日
  - YouTube のリフレッシュトークン: OAuth 同意画面を「本番環境」にすれば、使い続けるかぎり基本的に切れない（「テスト」のままだと7日）
  - Facebook ページのトークン: 期限なし（パスワードを変えたり、アプリの許可を外したりすると無効）

---

## 1. Instagram（リール）

### できること・前提

- **アカウントはプロアカウント（ビジネスかクリエイター）が必要。** 個人アカウントなら、Instagram アプリの 設定 → アカウントの種類とツール → プロアカウントに切り替える（無料）
- **新しく作るアプリは「Unified login（統合ログイン）」という方式だけになった**（2026年11月更新の[Meta の説明](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-instagram-login/migration-guide)）。Facebook ページは要らないが、アプリを**ビジネスポートフォリオ**（Meta の管理用の入れ物。無料）につなぐ必要がある
- 自分のアカウントだけに投稿するなら、アプリの審査（App Review）には出さない（アプリに役割を持つ人のアカウントは Standard Access で使える）
- 投稿の上限: 24時間あたりの上限がある（Meta の資料では 50件・100件の記載がある）。1日1本なら気にしなくてよい。接続テストで残りの枠を表示しておくと安心

### 手順（新しく始める人）

ボタンの名前は、**日本語の画面 / 英語の画面** の順に書いています。Meta の画面は日本語にしても、一部が英語のまま出ます。印の意味: ✅ 旧版で実物の画面を確認　📘 旧版の案内で確認された名称　❓ 公式の英語名からの訳。画面は変わる場合があるので、現在の画面と [Meta公式開発者資料](https://developers.facebook.com/docs/) を優先し、設定を案内する際は `docs/official-links.md` を参照する。

1. [Meta for Developers](https://developers.facebook.com/) に Facebook アカウントでログインし、「開始する」📘 で開発者として登録する
2. 右上の「**マイアプリ**」→「**アプリを作成**」📘（My Apps → Create App）。[直接開く](https://developers.facebook.com/apps/creation/)。名前は `my-reels-post`
3. ユースケースを選ぶ。**最初に出る「おすすめ」には Instagram が無い** ✅ ので、絞り込みを「**すべて**」に切り替えて、「**Instagramでメッセージとコンテンツを管理**」📘（Manage messaging & content on Instagram）を選び、「**次へ**」
4. ビジネスポートフォリオを選ぶ。無ければ**新しく作る**（名前は `my-reels`）。「現時点ではビジネスポートフォリオをリンクしない」📘 は**選ばない**
   - 選ばずに進むと、手順5の画面に「統合ログインでInstagram APIの設定を使用するには、ビジネスポートフォリオを選択する必要があります」✅ と出て止まる。そのときは、同じ画面の右の「**＋ Business…**」✅ を押してつなげばよい（アプリを作り直さなくてよい）
   - 作る画面では、名前とメールを入れる。**名前は、そのポートフォリオに追加したほかの人に見える。メールは Meta からの連絡用で、顧客には表示されない** ✅。ポートフォリオの名前には本名を入れず、メールはチャンネル専用のものがおすすめ。あとからビジネス設定で変えられる
5. 左の「**ユースケース**」→「**カスタマイズ**」📘（Use cases → Customize）を開き、左の「**API setup with Unified login**」✅（日本語の画面でも英語のまま。「統合ログイン」のこと）を押す
   - すぐ下の「FacebookログインによるAPI設定」✅ や「InstagramログインによるAPI設定」📘 ではない
6. 「**アプリを設定**」❓（Configure your app）→「**新しい設定を作成**」❓（Create new configuration）→「**この設定を使用**」❓（Use this configuration）を押す
   - 権限に `instagram_basic` と `instagram_content_publish` が入っていることを見る。メッセージの権限（`instagram_manage_messages`）は必ず入る（このキットは使わない）。広告（`ads_…`）は使わないので、外せるなら外す
   - リダイレクト URL（Redirect URL）と Webhook は、このキットでは使わない。空のままで進めるか試し、入れないと進めないときは画面を AI に見せる
7. **自分の Instagram を「Instagramテスター」として招待する。** 入口は2つあり、どちらでもよい
   - 同じ画面の「**アクセストークンを生成する**」📘（Generate access tokens）→「**アカウントを追加**」📘（Add account）
   - 見つからないとき: 左のメニューの「**アプリの役割**」→「**役割**」→「**メンバーを追加**」→「**Instagramテスター**」📘（App roles → Roles → Add People → Instagram Tester）を選び、投稿したい Instagram のユーザー名を入れて「**追加**」
8. **招待を承認する。** パソコンのブラウザで Instagram を開き、設定 →「**ウェブサイトのアクセス許可**」❓ →「**アプリとウェブサイト**」📘 →「**テスターへのご招待**」📘 →「**承認する**」📘。Meta の画面に戻ると、表にアカウントが出る
   - 出てこないとき: Instagram がプロアカウントか、アプリがビジネスポートフォリオにつながっているかを見る
9. 表のアカウントの横の「**トークンを生成**」📘（Generate token）を押し、投稿したいアカウント**だけ**を選んで「**許可**」📘。出てきたトークンを「**コピー**」📘 する。**1回しか表示されない**ので、そのまま次へ進む（この画面は撮らない）
10. GitHub の Secrets に `IG_ACCESS_TOKEN` として登録する。アカウントの番号は自動で調べるので、ほかには要らない（アカウントが2つ以上あって止まったときだけ、表示された番号を `IG_USER_ID` に登録する）
11. 接続テストを動かす（Actions → check → Run workflow）。GitHub接続がある場合はAIがコネクタまたは公式CLIで実行する。
12. トークンの期限を本人が画面で確認し（秘密情報の写った画面は送らない）、期限があればカレンダーに「作り直す日」を入れる

**左に「InstagramログインによるAPI設定」（API setup with Instagram login）だけが出る人（前からアプリを持っている人）:** その画面の「アカウントを追加」→「トークンを生成」で作った `IG` で始まるトークンを、同じ `IG_ACCESS_TOKEN` に登録すれば動く（60日で切れる）。

### 投稿のしかた（プログラムの中身）

3回の通信で投稿する:

1. 入れ物を作る: `POST /{IG_USER_ID}/media` に `media_type=REELS`、`video_url=動画の公開URL`、`caption=本文`、`share_to_feed=true`、（任意）`cover_url=表紙JPEGの公開URL`、**`is_ai_generated=true`（AIラベル）**
2. 動画の処理が終わるまで待つ: `GET /{入れ物のID}?fields=status_code` が `FINISHED` になるまで数十秒おきに確かめる（`ERROR` なら中止して Issue に ⚠️）
3. 公開: `POST /{IG_USER_ID}/media_publish` に `creation_id={入れ物のID}`

- 通信先は、`IG` で始まるトークンなら `graph.instagram.com`、Facebook ログインのトークンなら `graph.facebook.com`
- **動画は「公開URL」から Instagram が取りに来る。** GitHub の公開リポジトリの Releases に置けば、そのURLが使える
  - 非公開リポジトリにしたい場合は、URL を使わない「再開可能アップロード」（`upload_type=resumable` → `rupload.facebook.com` にファイルを送る）があるが、Meta の資料ではこれは「Facebook Login for Business を実装したアプリ」向け。最初は公開URL方式がかんたん

### トークンの更新（`IG` で始まるトークンだけ。60日ごと）

新しい方式のトークンは、切れたら手順9で作り直す。

- 期限が切れる前に次を開くと、新しい60日のトークンがもらえる（トークンが24時間以上前に作られていて、まだ有効なとき）:
  ```
  https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=<今のトークン>
  ```
- 返ってきたトークンで `IG_ACCESS_TOKEN` を登録し直す
- 自動化したいときは、月1回この更新を動かし、GitHub の Secrets を書き換えるワークフローを作る（Secrets の書き換えには「このリポジトリだけ・Secrets: Read and write」の Fine-grained トークンが要る）

### よくあるエラー

- `Application does not have permission` … スコープ（権限）が足りない。手順9でトークンを作り直す
- 動画の処理が `ERROR` … 縦 9:16、MP4（H.264 / AAC）、長さと容量が範囲内か確かめる
- `Invalid OAuth access token` … 期限切れ。更新するか作り直す

---

## 2. YouTube ショート

### まず知っておくこと（公開の制限）

- **監査を受けていない Google Cloud プロジェクトから API で上げた動画は、YouTube 側で「非公開」に固定される。**
  - [YouTube API サービスの監査フォーム](https://support.google.com/youtube/contact/yt_api_form)を出す（無料。数週間かかることがある）
  - 通るまでは、YouTube Studio で手で「公開」に切り替える。仕組み側では、非公開に固定されたら Issue に ⚠️ を出すようにしておく
- ショートの条件（縦長・3分以内）を投稿前に確かめ、外れていたら YouTube には出さない

### 手順（1回だけ）

1. [Google Cloud Console](https://console.cloud.google.com/) で新しいプロジェクトを作る
2. 「API とサービス」→「ライブラリ」で **YouTube Data API v3** を有効にする
3. 「OAuth 同意画面」を作る（User Type: 外部、アプリ名は何でも可）
   - **先に知っておくこと:** 「アプリを公開」が灰色で押せないという報告が複数ある（2026年10〜11月）。押せないときは無理に進めず、**動画を手で投稿する道**にする
   - 作ったら **「アプリを公開」で「本番環境」にする。** 「テスト」のままだとトークンが7日で切れて投稿が止まる
   - 確認前の警告画面が出るが、自分で使うだけなら「詳細」→「移動」で進めてよい
4. 「認証情報」→「認証情報を作成」→「OAuth クライアント ID」→ 種類 **デスクトップ アプリ** → クライアント ID とシークレットを、**その場で** Secrets の `YT_CLIENT_ID` / `YT_CLIENT_SECRET` に登録する（シークレットは作ったときしか全部見えない。手順5でも使うので、終わるまで画面を閉じない。メモには残さない）
5. **パソコンで** [`pc-guide.md`](pc-guide.md) のとおりに `yt.py auth` を動かし、**投稿したいチャンネルのアカウント**で許可する
   - スコープは `youtube.upload`（投稿）と `youtube.readonly`（接続テストでチャンネル名を見る）だけにする
6. 出てきた文字を、Secrets の `YT_REFRESH_TOKEN` に登録する
7. 接続テストで「チャンネル: ◯◯」と出れば完了

### 投稿の中身

- タイトル: キャプションの1行目 + ` #Shorts`（100文字以内）
- 説明欄: キャプション全文（出典・VOICEVOX表記入り）
- タグ: ハッシュタグから作る
- **AIラベル:** `status.containsSyntheticMedia=true`（「改変または合成されたコンテンツ」の申告）
- サムネイル: `thumbnails.set` で表紙画像を設定。チャンネルが未確認（電話番号の確認をしていない）だと失敗するので、失敗しても動画の投稿はそのままにして ⚠️ だけ出す
- 最初は様子を見たいときは、公開範囲を `unlisted`（限定公開）にする設定を Variables で切り替えられるようにしておく

### 監査フォームに出すときに要るもの

- プライバシーポリシーの URL（「自分のチャンネルに自分の動画を上げるためだけの個人用ツール。使う権限は upload と readonly だけ。データは第三者に渡さない」と書いたページ。リポジトリの `docs/privacy.md` を GitHub 上で見せればよい）
- 何に使うかの説明（英語）。「Personal tool that uploads my own videos to my own channel once a day after manual review」のように短く正直に

### YouTube の収益化について

YouTube は 2026年7月に、「テンプレートで作った似た動画の量産」「AIの人物が医療・お金・法律を語る動画」は収益化の対象外とはっきりさせた。この仕組みで作る動画も、**テーマごとに調べて構成を変え、人が確認する**ことで「量産」に見えないようにする。収益化できるかは YouTube の判断で、保証はできない。

---

## 3. Threads

### 手順

1. Meta for Developers で、Instagram とは**別に新しいアプリ**を作り、ユースケースは **Threads** を選ぶ（「おすすめ」に無ければ「すべて」に切り替える）
2. 権限は `threads_basic` と `threads_content_publish`
3. アプリの役割（Roles）で、自分の Threads アカウントを**テスター**として追加し、Threads アプリ（またはウェブ）の 設定 → アカウント → ウェブサイトのアクセス許可 で招待を承認する
4. **先にパソコンの準備をする:** [`pc-guide.md`](pc-guide.md) の1〜3を終わらせておく。次の手順で作るトークンは**1時間で切れることがあり、切れたあとでは長くできない**ため
5. トークンを作り（アプリの Threads の設定の画面にある「アクセストークンを生成」。見つからなければ画面を AI に見せる）、**すぐに** `threads.py exchange` を動かして60日のものに交換する（命令は pc-guide の4の表）。聞かれる「app secret」は、アプリの設定 → ベーシックの **Threads の** app secret。「もう長いトークンかも」と出て交換できなかったら、作ったトークンをそのまま使う
6. Secrets に `THREADS_ACCESS_TOKEN` として登録する（ユーザー ID は要らない）。接続テストで「アカウント: ◯◯」と出て、**次の日にもう一度動かしても出れば**完了。次の日に切れていたら、手順5から**新しいトークンで**やり直す
7. **60日ごとに作り直す。** カレンダーに予定を入れる。自動で延ばしたい人だけ、[Fine-grained トークン](https://github.com/settings/personal-access-tokens/new)を「このリポジトリだけ・Secrets: Read and write」で作り、`GH_SECRETS_TOKEN` として登録する（毎週、自動で延長する）。**リスク:** この鍵が漏れると、Secrets を書きかえられる

### 投稿の中身

- Instagram と同じ流れ（入れ物を作る `media_type=VIDEO` + `video_url` + `text` → 処理を待つ → 公開）
- **本文は500文字まで。** 長いキャプションは「1行目 + 出典のURL + 音声クレジット」に縮める（全文は Instagram・YouTube にある）
- **AIラベル:** API に指定する項目が無い（2026年12月時点）ので、本文の最後に「🤖 この動画はAIツール（合成音声など）で作成しています」と入れる
- トークンは60日で切れる。切れる前に `refresh_access_token`（`grant_type=th_refresh_token`）で更新するか作り直す

---

## 4. Facebook ページ（任意）

### できること・前提

- **個人のプロフィールには API で投稿できない。** Facebook「ページ」を作ってそこに投稿する
- 90秒以下の動画は**リール**として投稿する（API のリールは3〜90秒）。90秒を超える動画はページの通常の動画として投稿する
- キャプションは Instagram と同じ全文。表紙も同じ画像を設定する（失敗しても投稿は続け、⚠️ を出す）
- 自分のページに投稿するだけなら、アプリレビューやビジネス認証は要らない

### 手順（1回だけ）

1. **ページを作る**: Facebook にログインして [ページを作成](https://www.facebook.com/pages/create) を開く。ページ名（例: Instagram と同じアカウント名）とカテゴリ（例:「教育」）を入れて作る
2. **Meta のアプリに権限を足す**: [Meta for Developers](https://developers.facebook.com/apps/) で Instagram 用に作ったアプリを開く
   - 「ユースケース」→「ユースケースを追加」→ **「ページのすべてを管理」**を追加（見つからなければ「すべて」に切り替える）
   - 権限 `pages_show_list`、`pages_read_engagement`、`pages_manage_posts` を「追加」にする（表紙も付けるなら `pages_manage_engagement`、`pages_read_user_content` も）
3. **トークンを作る**: [グラフAPIエクスプローラ](https://developers.facebook.com/tools/explorer/) を開く
   - 右上の「Meta App」で手順2のアプリを選び、「ユーザートークンを取得」
   - 「許可」に手順2の権限を全部入れて **Generate Access Token** → ログイン画面で**手順1のページ**にチェックを入れて許可
4. **長期トークンにする**: 出てきたトークンを [アクセストークンデバッガー](https://developers.facebook.com/tools/debug/accesstoken/) に貼って「デバッグ」→ 一番下の **「アクセストークンを延長」** → 長期トークンをコピー
5. **ページのトークンを取る**: グラフAPIエクスプローラに戻り、「アクセストークン」欄に手順4の長期トークンを貼る。下の欄に `me/accounts?fields=id,name,access_token` と入れて**送信**
   - 手順1のページの `id` → **`FB_PAGE_ID`**、`access_token` → **`FB_PAGE_TOKEN`**
   - このページトークンは**期限なし**（デバッガーで「有効期限: なし」と出る）
6. GitHub の Secrets に `FB_PAGE_ID` と `FB_PAGE_TOKEN` を登録する
7. 接続テストで「ページ: ◯◯」「期限: なし」と出れば完了
8. 最初の投稿のあと、ログインしていないブラウザ（シークレットウィンドウ）でページを開き、動画が見えるか確かめる。見えないときはアプリが「開発」モードのままなので、アプリの画面上部で **「公開」（Live）** に切り替える（プライバシーポリシーの URL が求められる。「自分のページに自分の動画を上げるためだけの個人用ツール」と書いたページを用意する）

### リスク

- ページのトークンは期限がないぶん、**漏れたときの被害が長く続きます。** Secrets 以外に置かないでください。漏れたかもと思ったら、Facebook の設定でアプリの許可を外す

---

## 5. TikTok（自動投稿には対応していません）

TikTok の審査の決まりでは、個人だけで使うアプリは受け付けないとされているため（[審査の決まり](https://developers.tiktok.com/docs/en/app-review-guidelines)）、このキットには入れていません。出したいときは、【確認】Issue の動画をスマホに保存し、TikTok アプリから投稿してください（「AI生成コンテンツ」をオンにする）。

---

## 6. AIラベルのまとめ

- Instagram: `is_ai_generated=true`（API が受け付けなかったときはラベル無しで投稿を続け、ログに警告）
- YouTube: `status.containsSyntheticMedia=true`
- Threads: 本文の最後に AI 作成の表記
- Facebook: 本文の最後に AI 作成の表記
- TikTok（手で投稿）: アプリで「AI生成コンテンツ」をオン
- すでに投稿した動画には後から自動では付かない。アプリから手で付ける（Instagram: 投稿の「…」→「編集」→「AI情報」、YouTube Studio: 動画の詳細 →「改変または合成されたコンテンツ」）

---

## 7. 接続テストで見る項目（check.yml）

- Instagram: アカウント名、投稿数、今日の投稿枠の残り
- YouTube: チャンネル名
- Threads: アカウント名
- Facebook: ページ名、トークンの期限
- **投稿は絶対にしない**（テストで本番に出してしまう事故を防ぐ）
