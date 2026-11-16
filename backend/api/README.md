# api

**What lives here:** One file per outside service: `browser_api.py` (the browser the app drives) and the AI assistant connections: `claude_api.py` (Anthropic's Claude), `openai_compatible_api.py` (OpenAI, Ollama and any server that speaks the same format) and `command_api.py` (Claude Code and Codex run as a command).

**Look here when:** The browser will not open, or an AI assistant cannot be reached or rejects the key.

**Does not belong here:** Reading forms, deciding values, writing rules.

`upload_api.py` holds the embedded browser's pending file chooser. It waits for an explicit user choice,
binds the request to the originating page/input, rejects stale requests, and preserves selected files.

`learning_api.py` installs the application-session edit recorder. It receives complete field values,
keeps the latest edit during its short debounce, saves independently of page navigation, and suppresses
recording while the app fills. Password and verification controls are excluded. Status exposes saving,
paused and error states to the outer UI.
