@echo off
cd /d "%~dp0app"
set W=%1
if "%W%"=="" set W=1
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --workers %W%
