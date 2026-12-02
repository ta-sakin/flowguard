#!/usr/bin/env bash
set -euo pipefail

REPO_NAME="${1:-flowguard}"

if ! command -v gh &> /dev/null; then
  echo "GitHub CLI (gh) not found. Install on macOS via: brew install gh"
  exit 1
fi

git init -b main
git add .
git commit -m "feat: initial FlowGuard durable agentic workflow & MCP engine"
gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
echo "Repository live at https://github.com/$(gh api user -q .login)/$REPO_NAME"
