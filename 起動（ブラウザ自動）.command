#!/bin/bash
# YouTube Downloader 起動スクリプト（ブラウザ自動起動版）

cd "$(dirname "$0")"

echo "=========================================="
echo "YouTube Downloader を起動中..."
echo "=========================================="
echo ""

# バックグラウンドでFlaskサーバーを起動
python3 app.py &
SERVER_PID=$!

# サーバーの起動を待つ
echo "サーバーの起動を待っています..."
sleep 3

# ブラウザを開く
echo "ブラウザを開きます..."
open "http://localhost:8000"

echo ""
echo "=========================================="
echo "YouTube Downloader が起動しました！"
echo "=========================================="
echo ""
echo "終了するには Ctrl+C を押してください"
echo "=========================================="
echo ""

# サーバーの出力を待つ
wait $SERVER_PID
