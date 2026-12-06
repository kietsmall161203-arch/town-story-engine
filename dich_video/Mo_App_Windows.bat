@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Dang chuan bi app dich video (lan dau se lau hon mot chut)...
python -m pip install -q -r requirements.txt
if errorlevel 1 (
  echo.
  echo Chua co Python. Hay cai Python tu https://www.python.org/downloads/ ^(nho tick "Add Python to PATH"^) roi mo lai file nay.
  pause
  exit /b
)
python app.py
pause
