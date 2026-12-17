@echo off
cd /d "%~dp0"
python main.py
if errorlevel 1 (
    echo.
    echo Une erreur s'est produite. Verifiez que les dependances sont installees :
    echo   pip install -r requirements.txt
    pause
)
