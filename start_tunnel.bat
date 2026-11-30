@echo off
chcp 65001 >nul
cd /d "%~dp0"
rem เปิด URL สาธารณะให้บอท (Cloudflare Quick Tunnel ไม่ต้องสมัครบัญชี)
rem ต้องรัน run_bot.bat ค้างไว้ก่อน

set "CF="
where cloudflared >nul 2>&1 && set "CF=cloudflared"
if not defined CF if exist "%ProgramFiles(x86)%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles(x86)%\cloudflared\cloudflared.exe"
if not defined CF if exist "%ProgramFiles%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles%\cloudflared\cloudflared.exe"

if not defined CF (
    echo กำลังติดตั้ง cloudflared ...
    winget install --id Cloudflare.cloudflared -e --accept-source-agreements --accept-package-agreements
    if exist "%ProgramFiles(x86)%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles(x86)%\cloudflared\cloudflared.exe"
    if exist "%ProgramFiles%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles%\cloudflared\cloudflared.exe"
)

if not defined CF goto :fallback

echo.
echo ===== ก๊อปลิงก์ https://....trycloudflare.com ด้านล่าง ไปใส่ Webhook URL แล้วต่อท้ายด้วย /callback =====
echo.
"%CF%" tunnel --url http://localhost:5000
if not errorlevel 1 goto :end

:fallback
echo.
echo Cloudflare ใช้ไม่ได้ตอนนี้ เปลี่ยนไปใช้ localhost.run แทน
echo ===== ก๊อปลิงก์ https://....lhr.life ด้านล่าง ไปใส่ Webhook URL แล้วต่อท้ายด้วย /callback =====
echo.
ssh -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -R 80:localhost:5000 nokey@localhost.run

:end
pause
