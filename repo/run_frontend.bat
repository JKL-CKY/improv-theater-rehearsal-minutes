@echo off
echo 正在启动前端服务...
cd /d "%~dp0frontend"
call npm install
call npm run dev
pause
