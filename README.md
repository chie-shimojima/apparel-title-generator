# メルカリ出品タイトル自動生成ツール

アパレル商品画像をアップロードすると、AI（Gemini / OpenAI）が画像を分析し、事前定義されたキーワードリストから最適なワードを選択して、40文字以内のメルカリ出品タイトルを自動生成します。

## 推奨構成

| 項目 | 推奨 | 理由 |
|------|------|------|
| AI API | **Google Gemini** | 画像認識精度が高く、無料枠が充実。個人利用のコストが低い |
| Web UI | **Streamlit** | Pythonのみで完結、初心者にも扱いやすい |

## 必要環境

- Python 3.10 以上（3.11 推奨）
- インターネット接続
- Gemini API キー または OpenAI API キー

## インストール

```bash
cd apparel_title_generator

# 仮想環境の作成（推奨）
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# ライブラリのインストール
pip install -r requirements.txt
```

### pip コマンド（個別インストール）

```bash
pip install streamlit google-genai openai pydantic python-dotenv Pillow
```

## APIキーの設定

### 方法1: 環境変数（推奨）

```bash
cp .env.example .env
# .env を編集してAPIキーを設定
```

### 方法2: アプリ画面から入力

Streamlit のサイドバーに直接 API キーを入力できます。

### Gemini API キーの取得

1. [Google AI Studio](https://aistudio.google.com/apikey) にアクセス
2. 「Create API key」でキーを発行

## 実行方法

```bash
cd apparel_title_generator
source venv/bin/activate   # 仮想環境を使っている場合
streamlit run app.py
```

ブラウザが自動で開きます（通常 `http://localhost:8501`）。

## 使い方

1. サイドバーで AI プロバイダー（Gemini 推奨）と API キーを設定
2. 商品画像をアップロード
3. ブランド名・サイズを入力
4. 「タイトルを生成」ボタンをクリック
5. 生成されたタイトルをコピーしてメルカリに貼り付け

## ファイル構成

```
apparel_title_generator/
├── app.py              # Streamlit UI（メイン）
├── analyzer.py         # AI画像分析（Gemini / OpenAI）
├── keywords.py         # キーワードリスト定義
├── title_builder.py    # 40文字タイトル生成ロジック
├── requirements.txt    # 依存ライブラリ
├── .env.example        # 環境変数テンプレート
└── README.md           # このファイル
```

## 出力フォーマット

```
【目を引く特徴ワード】+ ブランド名 + アイテム別キーワード + カラー + サイズ
```

例: `【極美品】ザラ ボウタイ ボリューム袖 ブラウス パステルカラー M`

※ 文字数は必ず40文字以内に収めます。
