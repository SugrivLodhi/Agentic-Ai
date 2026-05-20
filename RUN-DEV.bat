@echo off
title RecruitAI - Starting Development Environment
color 0A

set ROOT=%~dp0
set BACKEND=%ROOT%backend
set AI_SVC=%ROOT%ai-service
set FRONTEND=%ROOT%frontend

echo.
echo ============================================================
echo   RecruitAI - Local Development Startup
echo ============================================================
echo.

:: ─── Check Docker ───────────────────────────────────────────────
echo [1/6] Checking Docker...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo  !! Docker is NOT running.
    echo     Please open Docker Desktop, wait for it to start,
    echo     then run this file again.
    echo.
    pause
    exit /b 1
)
echo  OK  Docker is running.

:: ─── Start Infrastructure ───────────────────────────────────────
echo.
echo [2/6] Starting infrastructure (Postgres, Redis, Qdrant, MinIO)...
docker compose -f "%ROOT%docker-compose.infra.yml" up -d
if %errorlevel% neq 0 (
    echo  !! Failed to start infrastructure. Check Docker Desktop.
    pause
    exit /b 1
)
echo  OK  Infrastructure running.
echo       Waiting 15 seconds for services to be ready...
timeout /t 15 /nobreak >nul

:: ─── Backend Setup ──────────────────────────────────────────────
echo.
echo [3/6] Setting up Backend Python environment...

if not exist "%BACKEND%\venv\" (
    echo  Creating virtual environment...
    python -m venv "%BACKEND%\venv"
)

echo  Installing backend dependencies (may take 2-3 minutes first time)...
"%BACKEND%\venv\Scripts\pip.exe" install -r "%BACKEND%\requirements.txt" -q
echo  OK  Backend dependencies ready.

:: ─── Run Migrations ─────────────────────────────────────────────
echo.
echo [4/6] Running database migrations...
cd /d "%BACKEND%"
"%BACKEND%\venv\Scripts\python.exe" -m alembic upgrade head
echo  OK  Migrations complete.

:: ─── AI Service Setup ───────────────────────────────────────────
echo.
echo [5/6] Setting up AI Service Python environment...

if not exist "%AI_SVC%\venv\" (
    echo  Creating virtual environment...
    python -m venv "%AI_SVC%\venv"
)

echo  Installing AI service dependencies (may take 3-5 minutes first time)...
"%AI_SVC%\venv\Scripts\pip.exe" install -r "%AI_SVC%\requirements.txt" -q
echo  OK  AI service dependencies ready.

:: ─── Frontend Setup ─────────────────────────────────────────────
echo.
echo [6/6] Setting up Frontend...
if not exist "%FRONTEND%\node_modules\" (
    echo  Installing npm packages (may take 2-3 minutes)...
    cd /d "%FRONTEND%"
    call npm install --legacy-peer-deps
    echo  OK  Frontend packages installed.
) else (
    echo  OK  node_modules already exists.
)

:: ─── Launch All Services ────────────────────────────────────────
echo.
echo ============================================================
echo  Launching all services in separate windows...
echo ============================================================
echo.

:: Backend window
start "RecruitAI - Backend :8000" cmd /k "cd /d "%BACKEND%" && venv\Scripts\activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"

timeout /t 3 /nobreak >nul

:: AI Service window
start "RecruitAI - AI Service :8001" cmd /k "cd /d "%AI_SVC%" && venv\Scripts\activate && uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload"

timeout /t 3 /nobreak >nul

:: RQ Worker window
start "RecruitAI - RQ Worker" cmd /k "cd /d "%AI_SVC%" && venv\Scripts\activate && python -m app.workers.worker_config"

timeout /t 2 /nobreak >nul

:: Frontend window
start "RecruitAI - Frontend :3000" cmd /k "cd /d "%FRONTEND%" && npm run dev"

:: ─── Done ───────────────────────────────────────────────────────
echo.
echo ============================================================
echo  RecruitAI is starting! Wait ~30 seconds then open:
echo.
echo   Frontend    : http://localhost:3000
echo   Backend API : http://localhost:8000/docs
echo   AI Service  : http://localhost:8001/docs
echo   Qdrant      : http://localhost:6333/dashboard
echo   MinIO       : http://localhost:9001
echo   RQ Monitor  : http://localhost:9181
echo.
echo  Demo login (after seeding):
echo   Email   : org.admin@acme.dev
echo   Password: Demo@123!
echo.
echo  To seed demo data, in the Backend window run:
echo    python -m app.db.seed
echo.
echo  IMPORTANT: Edit ai-service\.env and set your OpenAI key:
echo    OPENAI_API_KEY=sk-...
echo ============================================================
echo.
pause
