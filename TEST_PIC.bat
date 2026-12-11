@echo off
cd /d "%~dp0locust"
if not exist ..\resultats\pic mkdir ..\resultats\pic
locust -f scenarios\pic.py --headless -H http://127.0.0.1:8000 --html ..\resultats\pic\rapport.html --csv ..\resultats\pic\pic --only-summary > ..\resultats\pic\console.txt 2>&1
type ..\resultats\pic\console.txt
pause
