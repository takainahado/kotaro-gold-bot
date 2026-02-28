# コタロー X自動投稿 セットアップ手順

## 概要

```
X Developer Console（APIキー取得）
         ↓
   Tweepy投稿スクリプト
         ↓
   GitHub Actions（定時実行）
         ↓
   @コタローアカウント に自動投稿
```

## 投稿スケジュール

| 時間 (JST) | 内容 |
|------------|------|
| 07:00 | 朝の速報・価格サマリー |
| 12:00 | 昼のニュース解説 |
| 20:00 | 夕方の振り返り・翌日展望 |

---

## Step 1: X Developer API 設定

### 1.1 Developer Portal アクセス

https://console.x.com にアクセス（コタローのアカウントでログイン）

### 1.2 アプリ作成

1. 「Create App」をクリック
2. App Name: `kotaro-gold-bot` など
3. 「App created」後、Keys and tokens へ

### 1.3 APIキー取得（4種類）

| キー名 | 用途 |
|--------|------|
| API Key | OAuth 1.0a リクエスト署名 |
| API Key Secret | OAuth 1.0a リクエスト署名 |
| Access Token | ユーザー認証 |
| Access Token Secret | ユーザー認証 |

### 1.4 権限設定（重要）

1. Settings タブ → OAuth 1.0a settings
2. 「編集する」をクリック
3. **「読み取りと書き込み」** を選択
4. 「変更を保存する」

**権限変更後は Access Token を必ず再生成**

---

## Step 2: クレジット購入

Pay Per Use プランでは API利用にクレジット残高が必要。

https://console.x.com/credits

| 項目 | 金額 |
|------|------|
| 最小購入額 | $5 |
| 決済方法 | クレジットカード |

**残高 $0.00 では `402 Payment Required` で失敗**

---

## Step 3: GitHub リポジトリ作成

### 3.1 リポジトリ構成

```
kotaro-gold-bot/
├── .github/
│   └── workflows/
│       └── post.yml
├── post.py
└── README.md
```

### 3.2 ファイルをアップロード

このディレクトリの内容をリポジトリにプッシュ:

```bash
cd x-auto-post
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/[your-username]/kotaro-gold-bot.git
git push -u origin main
```

---

## Step 4: GitHub Secrets 設定

リポジトリ → Settings → Secrets and variables → Actions → New repository secret

| Secret名 | 値 |
|----------|-----|
| X_API_KEY | [Step 1で取得したAPI Key] |
| X_API_SECRET | [API Key Secret] |
| X_ACCESS_TOKEN | [Access Token] |
| X_ACCESS_TOKEN_SECRET | [Access Token Secret] |

---

## Step 5: テスト実行

1. リポジトリ → Actions タブ
2. 「Kotaro Gold Analyst Auto Post」ワークフロー選択
3. 「Run workflow」をクリック
4. 緑チェックが付けば成功

---

## 投稿テンプレート

| カテゴリ | 件数 | 用途 |
|----------|------|------|
| 朝の速報 | 3 | 価格サマリー、格言 |
| 昼のニュース | 3 | 中央銀行、指標解説 |
| 夕方の振り返り | 3 | マーケット分析 |
| プロンプト紹介 | 3 | Claude神プロンプト |
| 教育コンテンツ | 3 | 投資の基礎知識 |
| 逆張り視点 | 2 | ベアケース、リスク |

**合計: 17パターン**（日付ベースでローテーション）

---

## トラブルシューティング

| エラー | 原因 | 対処法 |
|--------|------|--------|
| 401 Unauthorized | APIキー無効 | Keys and tokens で Regenerate |
| 403 Forbidden | 権限不足 | OAuth 1.0a を Read and Write に変更 → Access Token 再生成 |
| 402 Payment Required | クレジット残高なし | $5 以上購入 |

---

## 運用チェックリスト

### セットアップ完了後

- [ ] X Developer アプリが作成されている
- [ ] OAuth 1.0a permissions が「Read and Write」
- [ ] クレジット残高 > $0.00
- [ ] GitHub Secrets に4つのキーが設定済み
- [ ] 手動実行でテスト投稿成功

### 日常運用

- [ ] 定時投稿が実行されている（Actions → workflow runs）
- [ ] クレジット残高の確認（月1回）
- [ ] 投稿のエンゲージメント確認（週1回）

---

## 今後の拡張

1. **リアルタイム価格取得**: Yahoo Finance API等で金・銀価格を取得し、投稿に含める
2. **YouTube Monitor連携**: ジム・リカーズ分析を自動で投稿に反映
3. **画像付き投稿**: Gemini画像生成でチャート画像を添付

---

## 関連ファイル

| ファイル | 説明 |
|---------|------|
| `post.py` | 投稿スクリプト |
| `.github/workflows/post.yml` | GitHub Actions設定 |
| `../prompts/gold-silver-prompts.md` | プロンプト集 |
| `../INSTRUCTIONS.md` | コタロー ペルソナバイブル |
