#!/usr/bin/env bash
# Print codex's latest answer in the session that received the given request file.
# Usage: answer.sh <absolute path of the request file>
set -euo pipefail

if ! session=$(grep -rlF --include='rollout-*.jsonl' -- "$1" ~/.codex/sessions | xargs -r ls -t | head -1) || [ -z "$session" ]; then
  echo "no codex session mentions $1" >&2
  exit 1
fi

jq -rs '
  map(select(.type == "response_item" and .payload.type == "message" and .payload.role == "assistant"))
  | last | .payload.content[].text
' "$session"
