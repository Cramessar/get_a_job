# layout

`AppShell` renders grouped navigation, local-storage context, a skip link and the workspace frame. `Brand` is the text wordmark with a rising-arrow mark; `Icon` supplies local decorative line icons. `PageHeader` and `Sheet` keep headings and panels consistent. These pieces do not fetch data.

`brand-mark.svg` supplies the favicon through Vite’s asset pipeline so it works with the backend’s `/assets` mount. Keep its geometry and light colors synchronized with `Brand.jsx` and the tokens.
