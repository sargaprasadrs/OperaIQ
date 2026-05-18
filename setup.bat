@echo off
REM OperaiQ Development Setup Script for Windows
setlocal

echo.
echo OperaiQ Development Environment Setup
echo ==========================================
echo.

REM Check prerequisites
echo Checking prerequisites...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed.
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo Node.js is not installed.
    exit /b 1
)

echo Prerequisites check passed.
echo.

REM Backend setup
echo Setting up Backend...
pushd backend

if not exist "venv" (
    python -m venv venv
    echo Virtual environment created.
)

call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Failed to activate backend virtual environment.
    popd
    exit /b 1
)

python -m pip install --upgrade pip
if errorlevel 1 (
    echo Failed to upgrade pip.
    popd
    exit /b 1
)

python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install backend dependencies.
    popd
    exit /b 1
)
echo Backend dependencies installed.

if not exist ".env" (
    copy .env.example .env
    echo Created .env file. Update it with your API keys.
)

popd

REM Frontend setup
echo.
echo Setting up Frontend...
pushd frontend

call npm install
if errorlevel 1 (
    echo Failed to install frontend dependencies.
    popd
    exit /b 1
)
echo Frontend dependencies installed.

if not exist ".env.local" (
    copy .env.example .env.local
    echo Created .env.local file.
)

popd

echo.
echo Setup complete.
echo.
echo Next steps:
echo 1. Update backend\.env with your GEMINI_API_KEY
echo 2. Start backend: cd backend ^&^& venv\Scripts\activate.bat ^&^& python main.py
echo 3. Start frontend: cd frontend ^&^& npm run dev
echo 4. Open http://localhost:3000 in your browser
echo.
echo For Docker setup: docker-compose up
