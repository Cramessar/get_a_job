# database

**What lives here:** The local database file: profile, saved answers, document records and the tracker. All SQL lives here.

**Look here when:** Something you saved is missing or will not save.

**Does not belong here:** Matching rules, browser code.

## Setup and resume import

`setup_database.py` persists the active getting-started step and reviewed/skipped status.
`resume_import_database.py` adds reviewed data in one transaction, fills only empty existing values,
and records source fingerprints to prevent reimporting the same job after a user corrects its title.

Answer records carry a reuse scope, repeated-field key and source URL without query parameters.
`answer_migration.py` preserves existing answer IDs and values while replacing the old wording-only
unique key. `for_application` filters out answers saved for another application.

`assistant_database.py` holds the saved AI assistant connections, including API keys. Keys never leave this folder except to the service they belong to.
