#!/bin/bash

# すでに起動しているか確認
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    # すでに起動している場合はブラウザだけ開く
    open -a "Google Chrome" "http://localhost:8000"
else
    # 起動していない場合はサーバーを起動してブラウザを開く
    cd "/Users/admin/Desktop/sabo-Company/ダウンローダー"
    nohup python3 app.py > /dev/null 2>&1 &
    sleep 2
    open -a "Google Chrome" "http://localhost:8000"
fi
