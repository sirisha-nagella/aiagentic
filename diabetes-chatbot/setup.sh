#!/bin/bash
set -e

echo "=== DiabetesCare AI — Setup ==="

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

# Check .env
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example — add your ANTHROPIC_API_KEY"
  exit 1
fi

# Python venv
if [ ! -d .venv ]; then
  echo "Creating Python virtual environment..."
  python3 -m venv .venv
fi
source .venv/bin/activate
echo "Installing Python dependencies..."
pip install -r backend/requirements.txt -q

# Seed ChromaDB if empty
python3 - <<'PYEOF'
import sys, os
sys.path.insert(0, os.getcwd())
from backend.rag.vector_store import DiabetesVectorStore
store = DiabetesVectorStore()
if store.count() == 0:
    print("Seeding ChromaDB with diabetes knowledge...")
    os.system("python -m backend.data.seed_knowledge")
else:
    print(f"ChromaDB already has {store.count()} documents.")
PYEOF

# Frontend deps
echo "Installing frontend dependencies..."
cd frontend && npm install --silent && cd ..

echo ""
echo "=== Setup complete! ==="
echo ""
echo "Start the system:"
echo "  Terminal 1 (backend):  source .venv/bin/activate && uvicorn backend.main:app --reload --port 8000"
echo "  Terminal 2 (frontend): cd frontend && npm run dev"
echo ""
echo "Open: http://localhost:3000"
