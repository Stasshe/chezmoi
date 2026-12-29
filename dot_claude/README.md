# Claude plugins

Managed hooks report session activity to Noctalia and shrink mode trackers at
session start. The status line displays session information.

`hooks/unverified-claim.py` (Stop) sends a reply back, at most once per human
message, when it asserts a state ("不要です", "できません") and nothing was
inspected since that message. The wording lives in `CLAIMS` and `NOT_CLAIMS`.
Why it exists: `docs/unverified-claim_INTENT.md` in the chezmoi repository.

Install manually:
```bash
/plugin marketplace add openai/codex-plugin-cc
/plugin install codex@openai-codex
/reload-plugins
/codex:setup

```

