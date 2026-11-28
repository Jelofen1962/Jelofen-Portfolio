@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 is required for this optional local server. You can also open index.html directly.
  pause
  exit /b 1
)
echo Open http://localhost:8000 in your browser. Press Ctrl+C to stop the server.
py -3 -m http.server 8000 --bind 127.0.0.1
pause
