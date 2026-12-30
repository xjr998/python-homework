@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0runtime\python\python.exe"
set "PATH=%~dp0runtime\ffmpeg\bin;%PATH%"
set "FFMPEG_PATH=%~dp0runtime\ffmpeg\bin\ffmpeg.exe"
set "FFPROBE_PATH=%~dp0runtime\ffmpeg\bin\ffprobe.exe"
if not exist "%PY%" goto fail
"%PY%" "tools\verify.py"
if errorlevel 1 goto fail
start "Q17 Resume Studio" cmd /k call "%~dp0tools\run_server.bat"
exit /b 0
:fail
echo Startup failed. Please extract the full ZIP and read README.md.
pause
exit /b 1
