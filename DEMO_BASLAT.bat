@echo off
chcp 65001 >nul
title Ceken Akinti Radari - Demo
cd /d "%~dp0"
echo.
echo  Ceken Akinti Radari - cankurtaran paneli aciliyor...
echo  (Internet yoksa da calisir: kayitli tahminler gosterilir.)
echo.
start "" /b python -m streamlit run src\app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false
timeout /t 8 /nobreak >nul
start "" http://localhost:8501
start "" /b python -m http.server 8791 --directory web
timeout /t 2 /nobreak >nul
start "" "http://localhost:8791/index.html#kiosk"
start "" "http://localhost:8791/tahmin.html"
echo  Panel tarayicida acildi: http://localhost:8501
echo  3B hikaye sayfasi (sergi modu, kendi kendine doner): http://localhost:8791/index.html#kiosk  - bir kez tikla, ses acilir
echo  Canli kiyi tahmini (API ham veri + formul adim adim): http://localhost:8791/tahmin.html
echo  Kapatmak icin bu pencereyi kapatin.
pause >nul
