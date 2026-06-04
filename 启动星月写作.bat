@echo off
title 星月写作Pro v7
color 0b

echo.
echo   ╔═══════════════════════════════════════╗
echo   ║        ✦ 星月写作Pro v7 ✦            ║
echo   ║     AI小说写作辅助工具                ║
echo   ╚═══════════════════════════════════════╝
echo.

:: 检查Node.js是否安装
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo   ❌ 未检测到Node.js，请先安装
    echo      下载地址：https://nodejs.org/
    pause
    exit /b
)

echo   📦 检测到 Node.js，启动服务中...
echo.

:: 检查端口是否被占用
netstat -ano | findstr :3000 >nul
if %errorlevel% equ 0 (
    echo   ⚠️ 端口3000已被占用，尝试关闭...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :3000') do (
        taskkill /f /pid %%a >nul 2>nul
    )
    timeout /t 2 /nobreak >nul
)

:: 启动服务器
node server.js

:: 如果服务退出，暂停显示错误
if %errorlevel% neq 0 (
    echo.
    echo   ❌ 服务异常退出，错误码：%errorlevel%
    echo      请检查 server.js 是否有语法错误
)

pause
