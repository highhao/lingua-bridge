@echo off
setlocal
cd /d "%~dp0frontend"
if not exist "node_modules\vite" (echo Frontend dependencies missing. Run npm ci first; see README.md. & pause & exit /b 1)
echo Open http://127.0.0.1:5173. Press Ctrl+C to stop.
call npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
pause
