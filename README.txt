GosyuinMap の公開用ページ一式（静的サイト）
作成：マーケティング担当、2026-11-24

このフォルダの中身をそのまま、無料の静的ホスティング（GitHub Pages、Cloudflare Pages、Netlify など）に上げれば動く。
外部のスクリプトやフォントは読み込まない（計測の SDK も js/ に置いた写し）。ビルドは不要。この README.txt は上げなくてよい。

  index.html      紹介ページ（App Store Connect の「マーケティング URL」）
  privacy.html    プライバシーポリシー、英語と日本語（「プライバシーポリシー URL」、必須）
  support.html    サポートと FAQ（「サポート URL」、必須）
  404.html        見つからない頁（GitHub Pages がどの深さでも自動で使う。リンクは https://gosyuinmap.github.io/ からの完全なアドレス）
  styles.css      共通のスタイル（明るい表示と暗い表示は端末の設定に従う）
  guides/         Google 検索の入口になる英語のガイド記事（2026-12-02）。index.html が一覧、how-to-pray-at-a-shrine.html、
                  hatsumode.html、shrine-or-temple.html。事実は寺社の公式、國學院大學、観光庁と JNTO などで確かめ、出典は各記事の末尾。
                  App Store へのリンクは ct=site_guide_<slug>。各頁に canonical、OG、構造化データ（Article）。直すときは頁の HTML を直接直す
  places/         寺社ごとの英語の頁（2026-12-04、379 頁と index.html）。scripts/site/place_pages.py が書く。手で直さず、
                  アプリのデータ（ShrineData_*.swift、shrine_images.json、seasonal_events.json）を直してから再生成する。
                  写真は Commons の 960 px の縮小を一度だけ取得して 800 px の WebP にし、サイトから配る（他所から読み込まない）。
                  App Store へのリンクは ct=place_<slug>（40 字まで）、一覧は ct=site_places_index。sitemap.xml の末尾に全 URL
  press.html      媒体向けのプレスキット（紹介文 50 語と 150 語、事実、アイコン、画面写真）。素材は images/press/
                  （1024 px のアイコン、appstore/screenshots/v1/raw と同じ画面の 1320 x 2868 の JPEG と縮小 JPEG）
  js/             訪問の計測（2026-12-03）。analytics.js が全頁の <head> から type="module" で読まれ、TelemetryDeck（アプリと同じ
                  App ID）に web.pageview と web.appstore_click を送る。SDK は @telemetrydeck/sdk 2.0.4 の dist/telemetrydeck.js を
                  そのまま写した telemetrydeck-2.0.4.js（MIT、telemetrydeck-LICENSE.txt）。クッキーと localStorage は使わず、
                  sessionStorage の乱数だけ。localhost と ?td_test=1 はテストモード。来たときの ct を App Store のリンクに付け替える。
                  頁を足したら <head> に <script type="module" src="/js/analytics.js"></script> を入れ、App Store のボタンには
                  data-td-button="<名前>" を付ける。送る値は docs/specs/analytics.md の「Web サイト」の節、説明は privacy.html 7 項
  sitemap.xml, robots.txt  検索エンジン向け。頁を足したら sitemap.xml にも足す
  images/         アプリのアイコン（app-icon.png、180 px の apple-touch-icon.png）、寺社の種類の絵 8 枚、共有用の画像（og.png）、スクリーンショット 6 枚（WebP）

■ 上げる前に埋めるもの（3 つ）

1. 連絡先メール（オーナーが決める）
   REPLACE-ME@example.com を、決めたアドレスに置き換える。
   場所：support.html の連絡先 2 か所（冒頭と末尾）、privacy.html の「Contact」と「お問い合わせ」の 2 か所。
   まとめて置き換えるコマンド（このフォルダで実行。you@example.org を実際のアドレスに）：
     sed -i '' 's/REPLACE-ME@example.com/you@example.org/g' support.html privacy.html
   確認：grep -c "REPLACE-ME" *.html がすべて 0 になること。

2. App Store のリンク（App Store Connect でアプリを登録した後）
   アプリが共有するリンクはすべてこの紹介ページ（https://gosyuinmap.github.io/?ct=...）。ページの App Store ボタン
   （ヒーロー、末尾、スマホの画面下の帯の 3 つ）が、開かれたときの ct をそのまま App Store のキャンペーンに渡す。
   埋めるのは index.html の 2 か所だけ：
     a. 末尾の <script> の APP_ID に App Store の Apple ID（数字だけ）、PROVIDER_TOKEN に App Store Connect の
        キャンペーンリンクの pt の値。入れるとボタンの文言が「Download on the App Store」に変わり、押すと App Store が開く。
     b. <head> の Smart App Banner の行のコメントを外し、APP_ID を同じ数字に。
   アプリ側は GosyuinMap/Models/AppLinks.swift の appStoreID と providerToken に同じ値を入れる。
   ID がない間、ボタンは「Coming soon to the App Store」で押しても何も出ない。仕組みは docs/specs/share-link.md。

3. スクリーンショット（2026-11-28 差し替え済み）
   images/screenshots/ の 6 枚は素の画面を 750 x 1630 の WebP（品質 84）に縮めたもの。PNG だと 1 枚 1 MB を超え、
   スマホの回線では上から少しずつしか描かれず、下半分が空いて見えたため。
     01-press-stamp.webp  伏見稲荷大社の刷り上がり（appstore/screenshots/v1/raw/01 と同じ画面）
     02-map.webp          京都の地図と伏見稲荷大社の概要シート（紹介ページのヒーロー用。ストアの 02 は東京の地図のまま）
     03-customs.webp  04-lock-screen.webp  05-shrine-guide.webp  06-stamp-book.webp  （v1/raw と同じ画面）
   撮り直したら、1320 x 2868 の素の画面から同じ大きさの WebP を作って上書きする。撮り方は docs/marketing/screenshot-shotlist.md。

■ ウェイトリスト（2026-11-28、公開前だけ）

   index.html の末尾の <script> の WAITLIST_FORM（オーナーの Google フォームの formResponse の URL）と
   WAITLIST_FIELDS（3 つの質問の entry.<数字>）を入れると、「Coming soon」の札の中にメール欄が出る。
   空のままなら欄は出ない。フォームの作り方とオーナーの手順は docs/marketing/funnel.md 6 章。
   公開（LIVE_FROM の時刻）や予約注文（PREORDER）の状態では欄は自動で消える。
   （ウェイトリストの説明は privacy.html から外れている。今の 7 項は Web サイトの計測。）

■ リンクを貼ったときの画像（og.png）とタグ

   images/og.png（1200 x 630）の元は appstore/og-source.html。直したら Playwright の Chromium で 1200 x 630、倍率 1 で撮り直す。
   公開の日に「Coming soon to iPhone.」を「Free on iPhone.」に替えて撮り直す（og:image:alt はそのままでよい）。
   og と twitter のタグは index、support、privacy の 3 頁にある。アドレスは https://gosyuinmap.github.io/ で書いてあるので、
   独自ドメインに移ったら 3 頁の og:url、og:image、twitter:image、canonical、guides/ と press.html の同じ値、404.html の https://gosyuinmap.github.io/ を直す。

■ 知っておくこと

- privacy.html の本文は appstore/PRIVACY_POLICY.html（最終更新 2026-11-24）と同じ。変えたのは連絡先メールを仮の値にしたことと、
  末尾の「掲載手順」の囲みを外したことだけ。ポリシーを改めるときは、元のファイルとこのページの両方を直す。
- 「App Store からダウンロード」のボタンは Apple の黒いバッジに似せて CSS と SVG で描いたもの（公式の画像はダウンロードが
  必要なので入れていない）。公開後は https://tools.applemediaservices.com/ から公式バッジを取得して差し替えるのが望ましい。
- ページの文面は appstore/APP_STORE_METADATA.md の掲載文と同じ事実（379 か所、約 150 m、iOS 26 以降、英語、登録と広告なし）に
  揃えてある。どれかが変わったら両方を直す。
