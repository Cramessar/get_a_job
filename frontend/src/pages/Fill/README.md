# Fill

**What lives here:** The Fill tab: open an application, fill the page, review each field.

**Look here when:** The fill results or buttons look or behave wrong.

**Does not belong here:** Server calls (they live in `src/api/`).


`useLearning.js` and `components/LearningStatus.jsx` display automatic saving, the latest destination,
and pause/resume controls. The manual Save answers now action flushes pending edits; a fill pass is
not required before learning.
