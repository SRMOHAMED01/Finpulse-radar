@echo off
setlocal
rem Change to repository root
cd /d "%~dp0.."
rem Activate virtual env
call .venv\Scripts\activate.bat
rem Run uvicorn
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000 --log-level warning
endlocal