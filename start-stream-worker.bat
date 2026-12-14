@echo off
setlocal
cd /d "%~dp0"
set "PYTHON=..\mvp\.venv\Scripts\python.exe"
if not exist "%PYTHON%" set "PYTHON=.venv-live\Scripts\python.exe"
if not exist "%PYTHON%" (echo Python environment missing. See README.md. & pause & exit /b 1)
echo Starting local streaming service at 127.0.0.1:8766. Press Ctrl+C to stop.
"%PYTHON%" speech-worker\web_stream.py
pause
