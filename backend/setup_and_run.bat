@echo off
echo Cleaning up old venv...
rmdir /s /q venv 2>nul
echo Creating new virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo Failed to create venv. Make sure Python is installed and in your PATH.
    pause
    exit /b %errorlevel%
)
echo Activating venv and installing dependencies...
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install flask flask-cors numpy
if %errorlevel% neq 0 (
    echo Failed to install dependencies.
    pause
    exit /b %errorlevel%
)
echo Setup complete! Starting server...
python app.py
pause
