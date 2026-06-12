#!/usr/bin/env bash
# Setup Trading Strategy Lab — clone, venv, install skill.
set -euo pipefail

REPO_URL="${TRADING_LAB_REPO:-https://github.com/connorteskey/perp-strategy-lab.git}"
INSTALL_DIR="${TRADING_LAB_DIR:-$HOME/perp-strategy-lab}"
HUB_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "=== Trading Strategy Lab setup ==="
echo "  repo:  $REPO_URL"
echo "  dir:   $INSTALL_DIR"

if [[ -d "$INSTALL_DIR/.git" ]]; then
  if git -C "$INSTALL_DIR" remote get-url origin &>/dev/null; then
    echo "→ Pulling latest..."
    git -C "$INSTALL_DIR" pull --ff-only || true
  else
    echo "→ Using local repo (no remote configured)"
  fi
elif [[ -d "$INSTALL_DIR" ]]; then
  echo "Directory exists but is not a git repo: $INSTALL_DIR"
  exit 1
else
  git clone "$REPO_URL" "$INSTALL_DIR"
fi

cd "$INSTALL_DIR"
python3 -m venv .venv
source .venv/bin/activate
pip install -q -r requirements.txt

echo "→ Installing Grok skill..."
cd "$HUB_DIR"
source .venv/bin/activate 2>/dev/null || python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt
python -m llm_tools_hub install skill-trading-lab --target grok

echo ""
echo "✓ Trading lab ready at $INSTALL_DIR"
echo "  cd \"$INSTALL_DIR\" && source .venv/bin/activate && python run.py list"