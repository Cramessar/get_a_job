// One field in the panel's list. A field left to the owner gets the assistant's suggestion (if any),
// a box to answer it, and a draft button for written questions.
const STATUS = { check: ['warn', '!', 'Needs a look'], blank: ['quiet', '○', 'Left blank'], filled: ['ok', '✓', 'Filled'],
  kept: ['quiet', '–', 'Kept as it was'] };
const KIND = { fact: 'Copied from your information', choice: 'Chosen from this question’s options', written: 'Written from your information' };
const WRITTEN = ['text', 'textarea'];

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function button(text, ghost, onClick) {
  const node = el('button', `gp-btn${ghost ? ' ghost' : ''} gp-small`, text);
  node.type = 'button';
  node.addEventListener('click', onClick);
  return node;
}

function suggestionBox(row, ctx, box) {
  const proposal = row.proposal;
  const wrap = el('div', 'gp-suggestion');
  wrap.append(el('span', 'gp-quiet', `AI suggestion · ${KIND[proposal.kind] || ''}`), el('span', 'gp-value', proposal.value));
  if (proposal.based_on.length) wrap.append(el('span', 'gp-quiet', `Based on: ${proposal.based_on.map((q) => `“${q}”`).join(' · ')}`));
  if (proposal.unbacked_figures.length) {
    wrap.append(el('span', 'gp-status warn', `! Not in your saved information: ${proposal.unbacked_figures.join(', ')}. Edit before using.`));
  } else if (proposal.look_first) {
    wrap.append(el('span', 'gp-quiet', 'Read this one before using it; it is not part of “Accept”.'));
  }
  const actions = el('div', 'gp-actions');
  actions.append(button('Use it', true, () => ctx.answer({ [row.field_id]: proposal.value }, 'accepted')),
    button('Edit first', true, () => { box.value = proposal.value; box.focus(); }));
  wrap.append(actions);
  return wrap;
}

function draftNotes(draft) {
  if (draft.problem) return el('span', 'gp-status warn', `! ${draft.problem}`);
  if (!draft.answer) return el('span', 'gp-quiet', `No draft: your saved information does not cover this. ${draft.missing || ''}`);
  const wrap = el('div', 'gp-draft');
  wrap.append(el('span', 'gp-quiet', 'A draft from the AI assistant is in the box. Read it, edit it, then press “Fill and save”.'));
  wrap.append(draft.based_on.length ? el('span', 'gp-quiet', `Based on: ${draft.based_on.map((q) => `“${q}”`).join(' · ')}`)
    : el('span', 'gp-status warn', '! The assistant did not point to anything in your saved information. Check every claim.'));
  if (draft.unbacked_figures.length) wrap.append(el('span', 'gp-status warn', `! Not in your saved information: ${draft.unbacked_figures.join(', ')}.`));
  if (draft.missing) wrap.append(el('span', 'gp-quiet', `Not covered by your information: ${draft.missing}`));
  return wrap;
}

function answerForm(row, ctx) {
  const form = el('form', 'gp-answer');
  const box = el(row.kind === 'textarea' || (ctx.drafts.get(row.field_id) || {}).answer ? 'textarea' : 'input', 'gp-input');
  box.setAttribute('aria-label', `Answer for ${row.label}`);
  box.placeholder = 'Your answer';
  box.required = true;
  const draft = ctx.drafts.get(row.field_id);
  if (draft && draft.answer) box.value = draft.answer;
  const actions = el('div', 'gp-actions');
  actions.append(el('button', 'gp-btn ghost gp-small', 'Fill and save'));
  if (ctx.assistant && WRITTEN.includes(row.kind) && !row.profile_key) {
    actions.append(button('Draft with AI', true, () => ctx.draft(row.field_id)));
  }
  form.append(box, actions);
  form.addEventListener('submit', (event) => { event.preventDefault(); ctx.answer({ [row.field_id]: box.value }, 'typed'); });
  return { form, box };
}

export function renderRow(row, ctx) {
  const [tone, icon, words] = STATUS[row.status] || STATUS.blank;
  const item = el('li');
  item.append(el('strong', '', row.label + (row.required ? ' (required)' : '')),
    el('span', `gp-status ${tone}`, `${icon} ${words}${row.value && row.status === 'filled' ? `: ${row.value}` : ''}`));
  if (row.note) item.append(el('span', 'gp-quiet', row.note));
  const open = (row.status === 'blank' || row.status === 'check') && row.kind !== 'file';
  if (open) {
    const { form, box } = answerForm(row, ctx);
    if (row.proposal) item.append(suggestionBox(row, ctx, box));
    item.append(form);
    if (ctx.drafts.has(row.field_id)) item.append(draftNotes(ctx.drafts.get(row.field_id)));
  }
  return item;
}
