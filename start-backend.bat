@echo off
setlocal
cd /d "%~dp0"
set "VOICE_PYTHON=..\mvp\.venv\Scripts\python.exe"
set "VOICE_SCRIPT=%~dp0speech-worker\process_audio.py"
if not exist "%VOICE_PYTHON%" (
    set "VOICE_PYTHON="
    set "VOICE_SCRIPT="
    echo Local WAV diagnostics unavailable. Gemini streaming is independent.
) else (
    set "VOICE_PYTHON=%~dp0..\mvp\.venv\Scripts\python.exe"
)
if not exist "backend\target\lingua-bridge-backend.jar" (echo Backend jar is missing. Build with Maven first. & pause & exit /b 1)
echo Starting local backend on 127.0.0.1:8081. Press Ctrl+C to stop.
java -jar "backend\target\lingua-bridge-backend.jar"
pause
