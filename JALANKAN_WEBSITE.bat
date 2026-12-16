@echo off
title Website Toko Sembako
cd /d "%~dp0"
echo ==========================================
echo       WEBSITE TOKO SEMBAKO
echo ==========================================
where python >nul 2>nul
if errorlevel 1 (
  echo Python belum terpasang. Silakan pasang Python terlebih dahulu.
  echo Unduh dari https://www.python.org/downloads/
  pause
  exit /b
)
echo Memasang kebutuhan aplikasi...
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Gagal memasang Flask. Periksa koneksi internet dan instalasi Python.
  pause
  exit /b
)
echo.
echo Website sedang dijalankan.
echo Buka browser dan kunjungi http://127.0.0.1:5000
echo Jangan tutup jendela hitam ini selama website digunakan.
echo.
python app.py
pause
