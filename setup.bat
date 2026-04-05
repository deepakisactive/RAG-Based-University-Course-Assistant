@echo off
echo ============================================
echo  UniRAG - University Course Assistant Setup
echo ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install Python 3.10+ from python.org
    pause
    exit /b 1
)
echo [OK] Python found

:: Create venv
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

:: Activate
call .venv\Scripts\activate.bat

:: Install deps
echo.
echo Installing dependencies (this may take a few minutes)...
pip install -r requirements.txt --quiet
echo [OK] Dependencies installed

:: Copy .env
if not exist ".env" (
    copy .env.example .env >nul
    echo [OK] Created .env file - please edit it and add your GROQ_API_KEY
) else (
    echo [OK] .env file already exists
)

:: Create dirs
if not exist "logs" mkdir logs
if not exist "outputs" mkdir outputs

echo.
echo ============================================
echo  Setup complete!
echo.
echo  Next steps:
echo  1. Edit .env and add your GROQ_API_KEY
echo     (free key at https://console.groq.com)
echo.
echo  2. Run the app:
echo     streamlit run app.py
echo.
echo  3. Or try the demo (no API key needed):
echo     python demo.py
echo ============================================
pause
