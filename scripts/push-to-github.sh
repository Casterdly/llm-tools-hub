#!/usr/bin/env bash
# Create GitHub repos and push llm-tools-hub + perp-strategy-lab.
set -euo pipefail

GH="${GH:-/opt/homebrew/bin/gh}"
USER="${GITHUB_USER:-connorteskey}"

if ! "$GH" auth status &>/dev/null; then
  echo "Not logged in. Run: gh auth login"
  exit 1
fi

echo "=== Pushing llm-tools-hub ==="
cd "$HOME/llm-tools-hub"
"$GH" repo create "$USER/llm-tools-hub" --public --source=. --remote=origin --push 2>/dev/null \
  || { git remote add origin "git@github.com:$USER/llm-tools-hub.git" 2>/dev/null || true; git push -u origin main; }

echo "→ Enable Pages: Settings → Pages → GitHub Actions"
"$GH" api -X PUT "repos/$USER/llm-tools-hub/pages" \
  -f build_type=workflow \
  -f source[branch]=main 2>/dev/null || echo "(enable Pages manually in repo settings)"

echo ""
echo "=== Pushing perp-strategy-lab ==="
cd "$HOME/Trading stratagy claud"
if [[ ! -d .git ]]; then
  git init
  git add .
  git commit -m "Initial release: perp strategy exploration lab"
fi
"$GH" repo create "$USER/perp-strategy-lab" --public --source=. --remote=origin --push 2>/dev/null \
  || { git remote add origin "git@github.com:$USER/perp-strategy-lab.git" 2>/dev/null || true; git push -u origin main; }

echo ""
echo "✓ Done"
echo "  Hub:    https://github.com/$USER/llm-tools-hub"
echo "  Pages:  https://$USER.github.io/llm-tools-hub/"
echo "  Trading: https://github.com/$USER/perp-strategy-lab"