# matching

**What lives here:** The rules that decide what happens to a field: fill, keep, leave blank, or flag. Pure functions: field and saved data in, decision out.

**Look here when:** A field got the wrong value, or was filled when it should have been left alone.

**Does not belong here:** Anything that touches the browser or the database.

`learning_rules.py` routes deliberate edits to Profile or the answer bank. Employer/role wording and
repeated entries stay application-specific. Data for excluded controls and scope rules is kept in
`normalization/alias_maps/learning_rules.json`. Similar questions still require review.

`answer_draft.py` decides which questions may get an AI draft, what the assistant is asked, and the check a draft goes through before it is shown.

`fill_proposals.py` asks the AI assistant about the fields left blank and keeps only the suggestions it can tie to the owner's information.
