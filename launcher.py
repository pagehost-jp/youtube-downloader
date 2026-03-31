#!/usr/bin/env python3
"""
YouTube Downloader Launcher
シンプルな起動スクリプト（ブラウザ自動起動なし）
"""
import os
import sys
from pathlib import Path

def main():
    # スクリプトのディレクトリを取得
    app_dir = Path(__file__).parent
    app_py = app_dir / 'app.py'

    print("=" * 50)
    print("YouTube Downloaderを起動中...")
    print("=" * 50)
    print("\nサーバーが起動したら、以下のURLをブラウザで開いてください:")
    print("\n  → http://localhost:8000\n")
    print("=" * 50)
    print("終了するには Ctrl+C を押してください")
    print("=" * 50)
    print()

    # Flaskサーバーを起動（直接実行）
    try:
        os.chdir(app_dir)
        os.execvp(sys.executable, [sys.executable, str(app_py)])
    except KeyboardInterrupt:
        print("\n\nYouTube Downloaderを終了します...")

if __name__ == '__main__':
    main()
