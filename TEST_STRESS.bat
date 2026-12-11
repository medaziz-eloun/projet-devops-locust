@echo off
cd /d "%~dp0locust"
if not exist ..\resultats\stress mkdir ..\resultats\stress
locust -f scenarios\stress.py --headless -H http://127.0.0.1:8000 --html ..\resultats\stress\rapport.html --csv ..\resultats\stress\stress --only-summary > ..\resultats\stress\console.txt 2>&1
type ..\resultats\stress\console.txt
pause
