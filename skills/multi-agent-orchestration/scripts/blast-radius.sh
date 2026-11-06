#!/usr/bin/env bash
# blast-radius.sh — Machine-computed blast radius & risk-tiering for orchestration
# Usage:
#   blast-radius.sh [git-diff-args...]
#   blast-radius.sh HEAD~1
#   blast-radius.sh --cached
#
# Tiers:
#   Tier 0: Docs-only (bypass LLM review, run deterministic verify only)
#   Tier 1: Standard (diff-only review with context slimming)
#   Tier 2: Critical (full adversarial review: Auth, Config, Idempotency, Workflows)

set -euo pipefail

DIFF_ARGS=("$@")
if [ ${#DIFF_ARGS[@]} -eq 0 ]; then
  # Default to unstaged + staged diff in working tree, or HEAD if clean
  if git status --porcelain | grep -q '^[ MADRCU]'; then
    DIFF_TARGET="HEAD"
  else
    DIFF_TARGET="HEAD~1..HEAD"
  fi
  FILES=$(git diff --name-only "$DIFF_TARGET" 2>/dev/null || git status --porcelain | awk '{print $2}')
else
  FILES=$(git diff --name-only "${DIFF_ARGS[@]}")
fi

if [ -z "$FILES" ]; then
  echo '{"tier": 0, "name": "empty", "action": "noop", "reason": "No files changed", "files": []}'
  exit 0
fi

# Sensitive patterns that trigger Tier 2 (Critical)
CRITICAL_PATTERNS=(
  "Auth"
  "Idempotency"
  "Config"
  "Settings"
  "\.github/workflows/"
  "package\.json"
)

# Executable code extensions
CODE_EXTENSIONS="\.js$|\.ts$|\.gs$|\.py$|\.sh$|\.html$|\.css$"

IS_TIER_2=0
HAS_CODE=0
FILE_COUNT=0
CRITICAL_FILE=""

while IFS= read -r file; do
  [ -z "$file" ] && continue
  FILE_COUNT=$((FILE_COUNT + 1))

  # Check critical
  for pat in "${CRITICAL_PATTERNS[@]}"; do
    if echo "$file" | grep -Eq "$pat"; then
      IS_TIER_2=1
      CRITICAL_FILE="$file"
      break
    fi
  done

  # Check if code
  if echo "$file" | grep -Eq "$CODE_EXTENSIONS"; then
    HAS_CODE=1
  fi
done <<< "$FILES"

# Format JSON output
FILES_JSON=$(echo "$FILES" | grep . | jq -R . | jq -s . 2>/dev/null || echo "[]")

if [ "$IS_TIER_2" -eq 1 ]; then
  cat <<EOF
{
  "tier": 2,
  "name": "critical",
  "action": "full_adversarial_review",
  "reason": "Touches sensitive path: $CRITICAL_FILE",
  "fileCount": $FILE_COUNT,
  "files": $FILES_JSON
}
EOF
elif [ "$HAS_CODE" -eq 0 ]; then
  cat <<EOF
{
  "tier": 0,
  "name": "docs-only",
  "action": "bypass_llm_review",
  "reason": "No executable code modified (docs, markdown, plans, logs only)",
  "fileCount": $FILE_COUNT,
  "files": $FILES_JSON
}
EOF
else
  cat <<EOF
{
  "tier": 1,
  "name": "standard",
  "action": "diff_only_review",
  "reason": "Standard source modification, eligible for context-slimming diff review",
  "fileCount": $FILE_COUNT,
  "files": $FILES_JSON
}
EOF
fi
