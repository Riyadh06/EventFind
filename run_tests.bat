@echo off
title EVENTFIND - Pytest Suite
cd /d "%~dp0"
echo Menjalankan 41 Unit & Integration Test...
.\venv\Scripts\python.exe -m pytest -v
pause
