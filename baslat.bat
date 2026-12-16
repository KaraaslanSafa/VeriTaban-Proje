@echo off
cd /d "%~dp0"
title Otel Rezervasyon Sunucusu
echo Sunucu baslatiliyor... Kapatmak icin bu pencerede Ctrl+C bas veya pencereyi kapat.
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
python backend/app.py
echo.
echo Sunucu durdu. Yukarida hata varsa ekran goruntusunu gonder.
pause
