@echo off
chcp 65001 >nul
set "PYTHON=C:\Users\zhang\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
start "映析服务" /min "%PYTHON%" "%~dp0server.py"
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:4173"
