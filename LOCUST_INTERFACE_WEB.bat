@echo off
cd /d "%~dp0locust"
start http://localhost:8089
locust -f locustfile.py -H http://127.0.0.1:8000
