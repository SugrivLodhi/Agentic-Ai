@echo off
title Frontend Install + Dev Server
cd /d C:\Users\Sugriv\Documents\Agentic-Ai\frontend
echo ============================================
echo STEP 1: Installing npm packages...
echo ============================================
call npm install --legacy-peer-deps
if errorlevel 1 (
    echo NPM INSTALL FAILED
    pause
    exit /b 1
)
echo.
echo ============================================
echo STEP 2: Starting Next.js dev server on port 3000...
echo ============================================
echo.
call npm run dev
pause
