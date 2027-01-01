# Claude plugins

Managed hooks report session activity to Noctalia and shrink mode trackers at
session start. The status line displays session information,
including the effort the session actually runs at.

These stop failures Claude kept repeating. Why each exists:
`docs/claude-hooks_INTENT.md` in the chezmoi repository.

- `hooks/reply-check.py` (Stop) sends a reply back, at most once per prompt, when
  it says nothing has to be done ("不要です", "変更はありません") without inspecting
  anything, asks for a `git push` that is already done, or answers a Japanese prompt
  in English.
- `hooks/plain-answer.py` (UserPromptSubmit) asks for a one-sentence answer with one
  example when Stasshe says the last reply made no sense ("つまり？").
- `permissions.ask` in `.chezmoitemplates/claude-settings.json` confirms every
  deploy or release command with Stasshe, in auto mode too.

Install manually:
```bash
/plugin marketplace add openai/codex-plugin-cc
/plugin install codex@openai-codex
/reload-plugins
/codex:setup

```

