// Runs inside the job application page. Types the values the app decided on into the fields the reader tagged
// with data-gaj-field, the way a person would: one field at a time, with the events the page listens for.
// Returns one outcome per field so the app can flag anything the page did not accept. Never submits.
(() => {
  if (window.__gajFill) return;
  const wait = (ms) => new Promise((done) => setTimeout(done, ms));
  const clean = (text) => (text || '').toLowerCase().replace(/\((required|optional)\)|[*✱]/g, ' ')
    .replace(/_/g, ' ').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  const visible = (el) => Boolean(el && el.getClientRects().length);
  const find = (id, root = document) => {
    const hit = root.querySelector(`[data-gaj-field="${CSS.escape(id)}"]`);
    if (hit) return hit;
    for (const el of root.querySelectorAll('*')) {
      if (el.shadowRoot) { const inner = find(id, el.shadowRoot); if (inner) return inner; }
    }
    return null;
  };
  const events = (el, names) => names.forEach((name) => el.dispatchEvent(new Event(name, { bubbles: true, composed: true })));
  // Pages built with React ignore a plain "el.value = ..."; the browser's own setter makes them notice.
  const setValue = (el, value) => {
    const proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, value);
    events(el, ['input', 'change']);
  };
  const press = (el) => {
    for (const name of ['pointerdown', 'mousedown', 'pointerup', 'mouseup']) {
      el.dispatchEvent(new MouseEvent(name, { bubbles: true, cancelable: true, composed: true }));
    }
    el.click();
  };
  // The same rule as the app's: exact wording first, then one choice that starts with or contains it.
  const pick = (wordings, labels) => {
    const cleaned = labels.map(clean);
    const exact = cleaned.findIndex((label) => wordings.includes(label));
    if (exact >= 0) return exact;
    const tests = [(label, w) => label.startsWith(`${w} `), (label, w) => ` ${label} `.includes(` ${w} `)];
    for (const test of tests) {
      const hits = cleaned.map((label, i) => (label && wordings.some((w) => test(label, w)) ? i : -1)).filter((i) => i >= 0);
      if (hits.length === 1) return hits[0];
      if (hits.length > 1) return -1;
    }
    return -1;
  };
  const choicesFor = (el) => {
    const listId = el.getAttribute('aria-controls') || el.getAttribute('aria-owns');
    const scope = (listId && el.getRootNode().getElementById?.(listId)) || document;
    return [...scope.querySelectorAll('[role="option"]')].filter(visible);
  };
  const tick = async (el) => {
    if (!el) return 'That choice is no longer on the page.';
    if (!el.checked) press(el);
    await wait(30);
    return el.checked ? '' : 'The page did not accept the tick.';
  };
  const fillChoiceBox = async (el, step) => {
    el.focus();
    press(el);
    setValue(el, step.value.slice(0, 40));
    for (const typed of [true, false]) {  // typing can filter the right choice away; then try the full list
      if (!typed) setValue(el, '');
      await wait(350);
      const choices = choicesFor(el);
      const index = pick(step.wordings || [clean(step.value)], choices.map((choice) => choice.textContent));
      if (index >= 0) { press(choices[index]); return ''; }
    }
    el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    return `None of the choices clearly matched “${step.value}”.`;
  };
  const pickSuggestion = async (el, step) => {
    setValue(el, step.value);
    for (let tries = 0; tries < 20; tries += 1) {
      await wait(150);
      const first = [...document.querySelectorAll(step.hint.pick_suggestion)].find(visible);
      if (first) { press(first); return ''; }
    }
    return 'The site offered no suggestions to choose from. Pick one on the page.';
  };
  const attach = (el, file) => {
    if (!file) return 'The saved file could not be read. Attach it on the page.';
    const bytes = Uint8Array.from(atob(file.base64), (c) => c.charCodeAt(0));
    const transfer = new DataTransfer();
    transfer.items.add(new File([bytes], file.filename, { type: file.type || 'application/octet-stream' }));
    el.files = transfer.files;
    events(el, ['input', 'change']);
    return el.files.length ? '' : 'The page did not accept the file.';
  };
  const fillOne = async (step, files) => {
    const el = find(step.field_id);
    if (!el) return 'That field is no longer on the page. Press “Fill this page” again.';
    if (step.hint && step.hint.pick_suggestion) return pickSuggestion(el, step);
    switch (step.kind) {
      case 'text': case 'textarea':
        el.focus(); setValue(el, step.value); el.blur();
        return el.value === step.value ? '' : 'The page changed the value after it was typed. Check it.';
      case 'select':
        el.selectedIndex = step.option_index; events(el, ['input', 'change']);
        return el.selectedIndex === step.option_index ? '' : 'The page did not accept the choice.';
      case 'radio': return tick(find(step.option_ids[0]));
      case 'checkbox': return tick(el);
      case 'checkbox_group':
        for (const id of step.option_ids) { const problem = await tick(find(id)); if (problem) return problem; }
        return '';
      case 'combobox': return fillChoiceBox(el, step);
      case 'file': return attach(el, step.document && files[step.document.id]);
      default: return `This kind of field (${step.kind}) is not filled by the extension yet.`;
    }
  };
  window.__gajFill = async (steps, files) => {
    const outcomes = [];
    for (const step of steps) {
      let note;
      try { note = await fillOne(step, files || {}); } catch (error) { note = `The page did not accept the value: ${error.message}`; }
      outcomes.push({ field_id: step.field_id, worked: !note, note: note || '' });
    }
    return outcomes;
  };
})();
