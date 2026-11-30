@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".env" (
    echo [ผิดพลาด] ไม่พบไฟล์ .env
    echo คัดลอก .env.example เป็น .env แล้วใส่ค่า LINE_CHANNEL_SECRET และ LINE_CHANNEL_ACCESS_TOKEN
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo กำลังสร้าง virtual environment ...
    python -m venv .venv || goto :fail
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :fail
)

echo เริ่มเซิร์ฟเวอร์ที่พอร์ต 5000 (กด Ctrl+C เพื่อหยุด)
".venv\Scripts\python.exe" -m expense_bot.app
pause
exit /b 0

:fail
echo [ผิดพลาด] ติดตั้งไม่สำเร็จ ตรวจว่าติดตั้ง Python แล้วและมีอินเทอร์เน็ต
pause
exit /b 1
