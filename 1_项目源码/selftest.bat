@echo off
cd /d "%~dp0"
set "PYTHONUTF8=1"
"runtime\python\python.exe" "tools\selftest.py"
pause
