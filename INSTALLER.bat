@echo off
cd /d "%~dp0"
python -m pip install -r app\requirements.txt -r locust\requirements.txt
pause
