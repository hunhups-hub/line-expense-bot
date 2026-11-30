@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem หยุดบอทตัวเก่าที่ใช้พอร์ต 5000 อยู่ แล้วเปิดใหม่ (ใช้หลังแก้โค้ด)
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":5000 " ^| findstr LISTENING') do (
    echo หยุดบอทตัวเก่า PID %%p
    taskkill /PID %%p /F >nul 2>&1
)
timeout /t 2 /nobreak >nul
call run_bot.bat
