# page

**What lives here:** Scripts the extension puts into a job application page. `page_scan.js` reads the form (generated from `backend/ingestion/page_scan.js`; do not edit here). `page_fill.js` types the values the app decided on, the way a person would, and reports what the page accepted.

`page_offer.js` is the small card that offers to fill, or to mark an application submitted. `page_watch.js` saves answers the person types after a fill. `app_presence.js` marks the app's own page so it knows the extension is installed.

**Look here when:** A field is not read, or the page does not take a value.

**Does not belong here:** Deciding what goes in a field; the app does that.
