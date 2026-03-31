# YouTube ダウンローダー

ローカルサーバーで動作するYouTubeダウンローダーです。

## 機能

- YouTubeのURLから動画情報を取得
- MP4（動画）とMP3（音声のみ）のダウンロードに対応
- 画質選択機能
- ローカルで高速にダウンロード

## セットアップ

### 1. 必要なライブラリをインストール

```bash
cd /Users/admin/Desktop/sabo-Company/ダウンローダー
pip3 install -r requirements.txt
```

### 2. サーバーを起動

#### ✨ 方法1: ダブルクリックで起動（おすすめ）

フォルダ内の以下のファイルをダブルクリック:

- **`起動.command`** - サーバーのみ起動（手動でブラウザを開く）
- **`起動（ブラウザ自動）.command`** - サーバー起動 + ブラウザ自動起動

#### 方法2: ターミナルから起動

```bash
python3 app.py
```

または

```bash
python3 launcher.py
```

### 3. ブラウザでアクセス

サーバーが起動したら、以下のURLを開いてください:

```
http://localhost:8000
```

## 使い方

1. YouTube URLを入力欄に貼り付け
2. 「取得」ボタンをクリック
3. MP4（動画）またはMP3（音声）を選択
4. 画質を選択（オプション）
5. 「ダウンロード」ボタンをクリック
6. `downloads/` フォルダに保存されます

## 注意事項

⚠️ **個人利用以外のYouTubeダウンロードは規約違反になる可能性があります。**

このツールは個人的な学習・バックアップ目的でのみ使用してください。

## ファイル構成

```
ダウンローダー/
├── app.py              # Flaskサーバー
├── requirements.txt    # 依存ライブラリ
├── templates/
│   └── index.html     # フロントエンド
├── static/            # CSS/JS（将来的に使用）
└── downloads/         # ダウンロードファイルの保存先
```

## トラブルシューティング

### エラー: `yt_dlp` が見つからない

```bash
pip3 install yt-dlp
```

### エラー: `flask` が見つからない

```bash
pip3 install flask
```

### ポート5000が使用中の場合

`app.py` の最後の行を変更：

```python
app.run(debug=True, port=8000)  # ポート番号を変更
```
