@echo off
cd /d "%~dp0locust"
if not exist ..\resultats\charge mkdir ..\resultats\charge
locust -f scenarios\charge.py --headless -H http://127.0.0.1:8000 --html ..\resultats\charge\rapport.html --csv ..\resultats\charge\charge --only-summary > ..\resultats\charge\console.txt 2>&1
type ..\resultats\charge\console.txt
pause
