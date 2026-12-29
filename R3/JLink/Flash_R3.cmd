@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "PATH=D:\Program Files\SEGGER\JLink_V954;%PATH%"
set "PYTHONUTF8=1"
"D:\Hermes-Desktop\hermes-agent\venv\Scripts\python.exe" -X utf8 "%~dp0libra_jlink.py" %1
set "rc=%errorlevel%"
popd
if /i not "%~1"=="--offline" pause
exit /b %rc%
