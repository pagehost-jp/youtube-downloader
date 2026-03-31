#!/bin/bash
# YouTube Downloader 起動スクリプト

cd "$(dirname "$0")"

echo "=========================================="
echo "YouTube Downloader を起動中..."
echo "=========================================="
echo ""
echo "ブラウザで以下のURLを開いてください:"
echo ""
echo "  👉 http://localhost:8000"
echo ""
echo "=========================================="
echo "終了するには Ctrl+C を押してください"
echo "=========================================="
echo ""

python3 app.py
