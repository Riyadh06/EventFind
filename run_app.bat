@echo off
title EVENTFIND - Search Engine
echo ============================================================
echo   MENJALANKAN MESIN PENCARI EVENTFIND (KELOMPOK 10)
echo ============================================================
echo.
cd /d "%~dp0"
echo Membuka Streamlit GUI pada http://localhost:8501 ...
echo Tekan Ctrl + C di jendela ini jika ingin menghentikan aplikasi.
echo.
.\venv\Scripts\python.exe -m streamlit run app.py
pause
