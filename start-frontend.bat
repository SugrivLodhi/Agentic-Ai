@echo off
title Frontend Dev Server (port 3000)
cd /d C:\Users\Sugriv\Documents\Agentic-Ai\frontend
set NODE_TLS_REJECT_UNAUTHORIZED=0
echo Starting Next.js dev server on http://localhost:3000 ...
call npm run dev
pause
