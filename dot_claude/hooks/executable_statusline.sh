#!/bin/bash
# Claude Code statusline: model name, pwd, branch, and the session's live effort.
#
# settings.json:
#   "statusLine": { "type": "command", "command": "bash ~/.claude/hooks/statusline.sh" }

input=$(cat)

MODEL=$(printf '%s' "$input" | jq -r '.model.display_name // "?"')
RAW_DIR=$(printf '%s' "$input" | jq -r '.workspace.current_dir // .cwd // "?"')
DIR="${RAW_DIR/#$HOME/\~}"

EFFORT=$(printf '%s' "$input" | jq -r '.effort.level // empty')

BRANCH=$(git -C "$RAW_DIR" branch --show-current 2>/dev/null)

printf '\033[38;5;39m%s\033[0m \033[38;5;244m%s\033[0m' "$MODEL" "$DIR"
[ -n "$BRANCH" ] && printf ' \033[38;5;214m(%s)\033[0m' "$BRANCH"
[ -n "$EFFORT" ] && printf ' \033[38;5;178m[%s]\033[0m' "$EFFORT"

printf '\n'
