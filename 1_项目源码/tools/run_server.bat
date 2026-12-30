@echo off
cd /d "%~dp0.."
set "PYTHONUTF8=1"
set "PATH=%CD%\runtime\ffmpeg\bin;%PATH%"
"runtime\python\python.exe" "launcher.py"
if errorlevel 1 echo Q17 server exited with an error. See logs\app.log.
pause
