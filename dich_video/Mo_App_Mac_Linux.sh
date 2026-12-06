#!/bin/bash
# Mở app dịch video. Trên Mac: nhấp chuột phải -> Open, hoặc chạy: bash dich_video/Mo_App_Mac_Linux.sh
cd "$(dirname "$0")"
echo "Đang chuẩn bị app dịch video (lần đầu sẽ lâu hơn một chút)..."
python3 -m pip install -q -r requirements.txt || { echo "Chưa có Python 3. Cài từ https://www.python.org/downloads/ rồi mở lại."; exit 1; }
python3 app.py
