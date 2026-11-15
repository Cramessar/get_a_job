# Fill components

`Welcome` presents the brand introduction and links to Profile, Documents and Saved answers. `OpenForm` starts the existing application flow. `FillActions`, `BrowserView`, `FillResults` and `FieldRow` show the active session and its field report. Presentation does not alter matching, browser control or submission behavior.

`BrowserUpload` brings container file selection into the outer app. It appears when the person clicks a site's
upload button, supports saved documents and host files, and asks the person to confirm the site's acceptance.
`useBrowserUpload` polls only while that application browser view is mounted. Normal non-Docker pickers stay native.

`LearningStatus` shows automatic saving state, the latest saved answer and its destination. Pause/resume is routed through the page hook; matching answers are reused by the existing Fill this page action.
