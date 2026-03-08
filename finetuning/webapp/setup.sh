#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
VENV_DIR="$REPO_ROOT/venv_qwen"

echo "========================================"
echo "  VoiceLab - Setup"
echo "========================================"
echo ""

# 1. Check Python venv
if [ ! -d "$VENV_DIR" ]; then
  echo "[1/4] Creating Python venv..."
  python3 -m venv "$VENV_DIR"
else
  echo "[1/4] Python venv found at $VENV_DIR"
fi

echo "[2/4] Installing Python dependencies..."
source "$VENV_DIR/bin/activate"
pip install -q -r "$SCRIPT_DIR/requirements.txt"

# 2. Check Node.js
if ! command -v node &> /dev/null; then
  echo "[3/4] Node.js not found. Installing via NodeSource..."
  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo bash -
  sudo apt-get install -y nodejs
else
  echo "[3/4] Node.js found: $(node --version)"
fi

# 3. Build frontend
echo "[4/4] Building frontend..."
cd "$SCRIPT_DIR/frontend"
npm install --silent
npm run build

echo ""
echo "========================================"
echo "  Setup complete!"
echo "========================================"
echo ""
echo "To start VoiceLab:"
echo ""
echo "  source $VENV_DIR/bin/activate"
echo "  cd $SCRIPT_DIR"
echo "  uvicorn backend.main:app --host 0.0.0.0 --port 8880"
echo ""
echo "Default credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "Environment variables (optional):"
echo "  VOICELAB_SECRET       - JWT secret key"
echo "  VOICELAB_MODEL_PATH   - Path to TTS model"
echo "  VOICELAB_ADMIN_USER   - Admin username"
echo "  VOICELAB_ADMIN_PASS   - Admin password"
echo ""
