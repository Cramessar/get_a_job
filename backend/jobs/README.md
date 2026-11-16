# jobs

**What lives here:** A fill run from start to finish: `fill_session_jobs.py` tracks open application tabs, `fill_page_jobs.py` runs read, decide, type, record.

**Look here when:** A fill stops halfway, loses its tab, or does not remember what you typed.

**Does not belong here:** The reading, deciding and typing themselves; jobs only coordinate the other folders.

## Embedded browser uploads

`upload_jobs.py` transfers the user's selected saved file or transient computer upload to the exact pending
chooser. Application-specific letters cannot be selected for another application. Transfers and fill runs
share a session lock so a background fill cannot race an explicit attachment.

`assistant_jobs.py` picks the AI assistant in use and passes questions to it; every AI feature goes through its `ask`.

`resume_reading_jobs.py` and `answer_draft_jobs.py` run the two AI helpers: reading a résumé, and drafting an answer for one field.

`fill_proposal_jobs.py` gets those suggestions for an open application and types in the ones the owner accepts.

`extension_jobs.py` and `extension_ai_jobs.py` serve the browser extension: planning a page, recording what it accepted, learning, AI suggestions and drafts, and the owner's own answers.
