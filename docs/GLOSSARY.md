# Glossary

- **Profile**: the facts about you that applications ask for: contact details, address, links, work eligibility, preferences, work history, education.
- **Fact**: one profile entry, such as "Email". The list of facts and the label wordings that point at each is `backend/normalization/alias_maps/profile_fields.json`.
- **Derived fact**: worked out from other entries, never typed: full name, location (city and state), current company and title (from the job marked as current), school and degree (from the education entry with the latest start).
- **Saved answer**: your answer to a question in a form's own words. It fills only when a form asks the same question with the same wording, ignoring capitals and punctuation.
- **Suggestion**: a saved answer to a similar question. Shown for you to accept, never filled automatically.
- **Document**: a résumé or cover letter file. The one "in use" for its kind is attached to matching upload boxes.
- **Fill**: one pass over the page showing in the browser window: read the fields, decide each, type the values.
- **Filled / Kept as it was / Left blank / Needs a look**: the four results a field can have. See the table in the README.
- **Learned**: an answer the app saved from what you typed on the page into a field it had left for you.
- **Site adapter**: the special rules for one application system (Greenhouse, Lever). Other sites use the general rules.
- **Application**: one row in the tracker, created when you open an address in the Fill tab.
- **Writing skill**: a JSON file that tells the letter writer how to write and what evidence it may use. One is loaded at a time.
- **Career evidence**: the facts about a person inside a writing skill, each with an id. A letter may only cite these, the résumé, and the posting.
- **Fit note**: a requirement in the posting that the supplied evidence does not show. Shown to you beside the letter, never inside it.
- **Evidence note**: one claim in the letter and the source it rests on.
