# ─────────────────────────────────────────────────────────────────────────────
# RecruitAI — Local Development Startup Script (PowerShell)
#
# Usage:
#   .\start-dev.ps1              # Start everything
#   .\start-dev.ps1 -Stop        # Stop all services
#   .\start-dev.ps1 -InfraOnly   # Start only infra (Postgres, Redis, Qdrant, MinIO)
#
# Prerequisites:
#   - Docker Desktop running
#   - Python 3.11+ installed
#   - Node.js 20+ installed
#   - pip, npm available
# ─────────────────────────────────────────────────────────────────────────────

param(
    [switch]$Stop,
    [switch]$InfraOnly,
    [switch]$SkipInstall
)

$ROOT = $PSScriptRoot
$BACKEND  = "$ROOT\backend"
$AI_SVC   = "$ROOT\ai-service"
$FRONTEND = "$ROOT\frontend"

function Write-Step { param($msg) Write-Host "`n>>> $msg" -ForegroundColor Cyan }
function Write-OK   { param($msg) Write-Host "  [OK] $msg"    -ForegroundColor Green }
function Write-Warn { param($msg) Write-Host "  [!!] $msg"    -ForegroundColor Yellow }
function Write-Err  { param($msg) Write-Host "  [ERR] $msg"   -ForegroundColor Red }

# ─── STOP ─────────────────────────────────────────────────────────────────────
if ($Stop) {
    Write-Step "Stopping all services..."
    docker compose -f "$ROOT\docker-compose.infra.yml" down
    Get-Process | Where-Object { $_.MainWindowTitle -match "uvicorn|next dev" } | Stop-Process -Force -ErrorAction SilentlyContinue
    Write-OK "All services stopped."
    exit 0
}

# ─── CHECK DOCKER ─────────────────────────────────────────────────────────────
Write-Step "Checking Docker..."
$dockerRunning = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Err "Docker is not running. Please start Docker Desktop and try again."
    exit 1
}
Write-OK "Docker is running."

# ─── START INFRA ──────────────────────────────────────────────────────────────
Write-Step "Starting infrastructure services (Postgres, Redis, Qdrant, MinIO)..."
docker compose -f "$ROOT\docker-compose.infra.yml" up -d
if ($LASTEXITCODE -ne 0) {
    Write-Err "Failed to start infrastructure. Check Docker logs."
    exit 1
}
Write-OK "Infrastructure containers started."

Write-Host "  Waiting 10 seconds for services to be ready..." -ForegroundColor Gray
Start-Sleep -Seconds 10

if ($InfraOnly) {
    Write-OK "Infrastructure running. URLs:"
    Write-Host "  PostgreSQL : localhost:5432"
    Write-Host "  Redis      : localhost:6379"
    Write-Host "  Qdrant     : http://localhost:6333"
    Write-Host "  MinIO      : http://localhost:9000  (Console: http://localhost:9001)"
    Write-Host "  RQ Dash    : http://localhost:9181"
    exit 0
}

# ─── BACKEND SETUP ────────────────────────────────────────────────────────────
Write-Step "Setting up Backend (FastAPI)..."

if (-not (Test-Path "$BACKEND\venv")) {
    Write-Host "  Creating Python virtual environment..." -ForegroundColor Gray
    python -m venv "$BACKEND\venv"
}

$pipExe  = "$BACKEND\venv\Scripts\pip.exe"
$pyExe   = "$BACKEND\venv\Scripts\python.exe"

if (-not $SkipInstall) {
    Write-Host "  Installing Python dependencies (this may take a minute)..." -ForegroundColor Gray
    & $pipExe install -r "$BACKEND\requirements.txt" -q
    if ($LASTEXITCODE -ne 0) { Write-Warn "Some backend packages failed. Check requirements.txt." }
    else { Write-OK "Backend dependencies installed." }
}

# Run Alembic migrations
Write-Host "  Running database migrations..." -ForegroundColor Gray
Push-Location $BACKEND
& $pyExe -m alembic upgrade head 2>&1 | Out-String | Write-Host
Pop-Location
Write-OK "Migrations complete."

# ─── AI SERVICE SETUP ────────────────────────────────────────────────────────
Write-Step "Setting up AI Service..."

if (-not (Test-Path "$AI_SVC\venv")) {
    python -m venv "$AI_SVC\venv"
}

$aiPipExe = "$AI_SVC\venv\Scripts\pip.exe"
$aiPyExe  = "$AI_SVC\venv\Scripts\python.exe"

if (-not $SkipInstall) {
    Write-Host "  Installing AI service dependencies (may take several minutes)..." -ForegroundColor Gray
    & $aiPipExe install -r "$AI_SVC\requirements.txt" -q
    if ($LASTEXITCODE -ne 0) { Write-Warn "Some AI packages failed. Check requirements.txt." }
    else { Write-OK "AI service dependencies installed." }
}

# ─── FRONTEND SETUP ──────────────────────────────────────────────────────────
Write-Step "Setting up Frontend (Next.js)..."

if (-not (Test-Path "$FRONTEND\node_modules")) {
    Write-Host "  Installing npm dependencies (this may take a minute)..." -ForegroundColor Gray
    Push-Location $FRONTEND
    npm install --legacy-peer-deps 2>&1 | Select-String -Pattern "error|warn" | Write-Host
    Pop-Location
    Write-OK "Frontend dependencies installed."
}

# ─── LAUNCH SERVICES ─────────────────────────────────────────────────────────
Write-Step "Starting application services in separate windows..."

# Backend
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Write-Host 'BACKEND — FastAPI on :8000' -ForegroundColor Cyan; " +
    "Set-Location '$BACKEND'; " +
    ".\venv\Scripts\activate; " +
    "uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
) -WindowStyle Normal

Start-Sleep -Seconds 3

# AI Service
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Write-Host 'AI SERVICE — FastAPI on :8001' -ForegroundColor Magenta; " +
    "Set-Location '$AI_SVC'; " +
    ".\venv\Scripts\activate; " +
    "uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload"
) -WindowStyle Normal

Start-Sleep -Seconds 3

# RQ Worker
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Write-Host 'RQ WORKER — Resume processor' -ForegroundColor Yellow; " +
    "Set-Location '$AI_SVC'; " +
    ".\venv\Scripts\activate; " +
    "python -m app.workers.worker_config"
) -WindowStyle Normal

Start-Sleep -Seconds 2

# Frontend
Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "Write-Host 'FRONTEND — Next.js on :3000' -ForegroundColor Blue; " +
    "Set-Location '$FRONTEND'; " +
    "npm run dev"
) -WindowStyle Normal

# ─── SUMMARY ─────────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host "  RecruitAI is starting up! URLs:" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════════" -ForegroundColor Green
Write-Host ""
Write-Host "  Frontend (UI)     : http://localhost:3000" -ForegroundColor White
Write-Host "  Backend API       : http://localhost:8000" -ForegroundColor White
Write-Host "  API Docs (Swagger): http://localhost:8000/docs" -ForegroundColor White
Write-Host "  AI Service        : http://localhost:8001" -ForegroundColor White
Write-Host "  AI Service Docs   : http://localhost:8001/docs" -ForegroundColor White
Write-Host "  Qdrant Dashboard  : http://localhost:6333/dashboard" -ForegroundColor White
Write-Host "  MinIO Console     : http://localhost:9001" -ForegroundColor White
Write-Host "    (user: minioadmin / pass: MinioRecruit2026)" -ForegroundColor Gray
Write-Host "  RQ Dashboard      : http://localhost:9181" -ForegroundColor White
Write-Host ""
Write-Host "  Demo Login (after seeding):" -ForegroundColor White
Write-Host "    Email   : org.admin@acme.dev" -ForegroundColor Gray
Write-Host "    Password: Demo@123!" -ForegroundColor Gray
Write-Host ""
Write-Host "  To seed demo data, run in the backend window:" -ForegroundColor Yellow
Write-Host "    python -m app.db.seed" -ForegroundColor Yellow
Write-Host ""
Write-Host "  IMPORTANT: Add your OpenAI API key to ai-service\.env" -ForegroundColor Red
Write-Host "    OPENAI_API_KEY=sk-..." -ForegroundColor Red
Write-Host ""
