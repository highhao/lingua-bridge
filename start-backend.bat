@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\target\lingua-bridge-backend.jar" (echo Backend jar is missing. Build with Maven first. & pause & exit /b 1)
echo Starting local backend on 127.0.0.1:8081. Press Ctrl+C to stop.
java -jar "backend\target\lingua-bridge-backend.jar"
pause
