// Only deliberate edits to application controls are remembered. Not a keystroke log.
// The backend keeps the latest field value and persists it after a short idle interval.
(() => {
  if (window.__gajLearning) return;
  const scan = __SCAN__;
  const edited = new Map();
  const delayed = new Set();
  const state = window.__gajLearning = { muted: false, reset: () => {
    edited.clear(); delayed.forEach(clearTimeout); delayed.clear();
  } };
  const send = (field) => {
    if (!field || state.muted) return;
    edited.set(field.field_id, field);
    return window.__gajRemember(field).catch(() => {}); // the app reports persistence errors separately
  };
  const find = (target, rows) => rows.find((row) => row.field_id === target.dataset.gajField
    || row.options.some((option) => option.option_id === target.dataset.gajField));
  const afterChoice = (target) => {
    const timer = setTimeout(() => { delayed.delete(timer); send(find(target, scan())); }, 50);
    delayed.add(timer);
  };
  const capture = (event) => {
    if (!event.isTrusted || state.muted || event.isComposing) return;
    const path = event.composedPath();
    const target = path.find((node) => node instanceof Element && node.matches('input,select,textarea,[role="combobox"],[contenteditable="true"]'));
    if (!target || target.type === 'password' || target.type === 'file') return;
    const row = find(target, scan());
    if (!row) return;
    const choice = ['select', 'radio', 'checkbox', 'checkbox_group'].includes(row.kind);
    if (event.type !== 'input' && !choice && !edited.has(row.field_id)) return;
    // A search-style dropdown is committed when a choice is shown or the input loses focus.
    // Do not learn its transient search text as an answer.
    if (row.kind === 'combobox' && event.type === 'input') {
      edited.set(row.field_id, { ...row, current_value: '' });
      return;
    }
    send(row);
  };
  ['input', 'change', 'focusout'].forEach((name) => document.addEventListener(name, capture, true));
  // Custom dropdowns often update a hidden value or chip after clicking an option.
  document.addEventListener('pointerdown', (event) => {
    if (!event.isTrusted || state.muted) return;
    const option = event.composedPath().find((node) => node instanceof Element && node.matches('[role="option"]'));
    if (!option) return;
    const list = option.closest('[role="listbox"]');
    const inputs = [...document.querySelectorAll('[role="combobox"],input[aria-autocomplete="list"]')];
    const target = inputs.find((input) => list?.id && [input.getAttribute('aria-controls'), input.getAttribute('aria-owns')].includes(list.id))
      || inputs.find((input) => edited.has(input.dataset.gajField));
    if (target) afterChoice(target);
  }, true);
  state.flush = () => {
    if (state.muted) return;
    const rows = scan();
    return Promise.all([...edited.keys()].map((id) => send(rows.find((row) => row.field_id === id))));
  };
  // Send the last value before Next/Continue can remove the current page's controls.
  document.addEventListener('pointerdown', (event) => {
    if (event.isTrusted && event.target.closest?.('button,a,input[type="submit"]')) state.flush();
  }, true);
  document.addEventListener('keydown', (event) => {
    if (!event.isTrusted || state.muted || event.key !== 'Enter') return;
    state.flush();
    const target = event.composedPath().find((node) => node instanceof Element && node.matches('[role="combobox"]'));
    if (target) afterChoice(target);
  }, true);
  window.addEventListener('pagehide', state.flush);
})();
