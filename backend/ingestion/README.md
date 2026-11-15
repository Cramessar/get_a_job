# ingestion

**What lives here:** `page_scan.js` and `page_fields_ingest.py` read the form on a page into our standard field rows. `resume_text_ingest.py` reads the words out of a résumé file.

**Look here when:** A field on the page is missing or mislabelled, or the letter writer did not get your résumé's text.

**Does not belong here:** Deciding what goes in a field or a letter.

`resume_profile_ingest.py`, `resume_entries_ingest.py`, and `resume_dates_ingest.py` produce local,
editable import candidates from extracted text. They never save to Profile or call an AI API. Section
headings and vocabulary live in `normalization/alias_maps/resume_sections.json`. Dates retain precision.

`page_capture.js` observes trusted form edits, dropdown selection and navigation boundaries. It shares
labels and grouping with the scanner; it does not log keys, inspect passwords or submit forms.
The scanner also recognises button-style comboboxes and disambiguates repeated labels.

`resume_ai_ingest.py` holds what the AI assistant is asked when reading a résumé, and the check that keeps only details found in the résumé's own text.
