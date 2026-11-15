# api

**What lives here:** One file per outside service: `browser_api.py` (the browser the app drives) and `claude_api.py` (Anthropic's Claude, which writes cover letters).

**Look here when:** The browser will not open, or Claude cannot be reached or rejects the key.

**Does not belong here:** Reading forms, deciding values, writing rules.

`upload_api.py` holds the embedded browser's pending file chooser. It waits for an explicit user choice,
binds the request to the originating page/input, rejects stale requests, and preserves selected files.
