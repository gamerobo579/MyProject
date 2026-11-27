#!/usr/bin/env bash
# Start API (:8000) and Vite (:5173) together; Ctrl+C stops both.
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "No .env yet — copying .env.example"; cp .env.example .env; }
(cd backend && exec .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000) &
API=$!
trap 'kill $API 2>/dev/null' EXIT
cd frontend && npx vite --host 127.0.0.1 --port 5173 --strictPort
