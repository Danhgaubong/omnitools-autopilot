#!/bin/zsh
set -euo pipefail

export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"
REPO_DIR="/Users/nhungalostore/Projects/omnitools-autopilot"
LOG_DIR="$REPO_DIR/logs"
mkdir -p "$LOG_DIR"
LOG_FILE="$LOG_DIR/autopilot.log"

{
  echo "=========================================="
  echo "[$(date -u '+%Y-%m-%dT%H:%M:%SZ')] Starting OmniTools Daily Autopilot"

  cd "$REPO_DIR"
  /usr/bin/python3 "$REPO_DIR/scripts/build_pseo.py" --advance-drip

  if ! git diff --quiet || [ -n "$(git ls-files --others --exclude-standard)" ]; then
    git add data/autopilot_state.json docs/
    git commit -m "chore(autopilot): daily evergreen SEO expansion ($(date '+%Y-%m-%d'))"
    git push origin main
    echo "[Autopilot] Pushed new pages to GitHub Pages CDN. Waiting 25s before IndexNow ping..."
    sleep 25
    /usr/bin/python3 "$REPO_DIR/scripts/build_pseo.py" --ping-indexnow
  else
    echo "[Autopilot] Catalog fully unlocked; refreshing IndexNow ping."
    /usr/bin/python3 "$REPO_DIR/scripts/build_pseo.py" --ping-indexnow
  fi

  echo "[$(date -u '+%Y-%m-%dT%H:%M:%SZ')] Autopilot cycle completed."
} >> "$LOG_FILE" 2>&1
