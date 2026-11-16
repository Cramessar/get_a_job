# alias_maps

**What lives here:** `profile_fields.json`: every fact the profile holds and the label wordings that point at it. `option_synonyms.json`: choices that mean the same thing. Safe to edit without code changes.

**Look here when:** A label should fill from the profile but does not, or a dropdown choice is not recognised.

**Does not belong here:** Code.

`learning_rules.json` defines private-field exclusions and question wording that needs an application
context. Add vocabulary here instead of embedding new question strings in Python or JavaScript.

`draft_rules.json`: wordings of questions only the applicant can answer, which the AI assistant never drafts.
