@echo off
cd /d "%~dp0"
"runtime\python\python.exe" "tools\compress_video.py" "%~1"
pause
