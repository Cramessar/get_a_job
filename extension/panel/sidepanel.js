// The side panel: asks the background worker to fill, suggest, draft or learn on the tab beside it,
// and shows what happened. Every value comes from the app; nothing is typed until the owner presses a button.
import { renderRow } from './rows.js';

const $ = (id) => document.getElementById(id);
const ORDER = ['check', 'blank', 'filled', 'kept'];
const ASKABLE = ['text', 'textarea', 'select', 'radio', 'checkbox_group', 'combobox'];
const state = { application: null, assistant: null, drafts: new Map() };

const ask = (type, extra = {}) => new Promise((done) => chrome.runtime.sendMessage({ type, ...extra }, done));

// The tab this panel works on. "?tab=" is for the extension's own tests.
async function targetTab() {
  const given = Number(new URLSearchParams(location.search).get('tab'));
  if (given) return given;
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab && tab.id;
}

function say(text, warn = false) {
  $('message').hidden = !text;
  $('message').textContent = text || '';
  $('message').className = `gp-message${warn ? ' warn' : ''}`;
}

function setBusy(busy) {
  document.querySelectorAll('button').forEach((node) => { node.disabled = busy; });
}

async function run(type, busyText, extra = {}) {
  setBusy(true);
  say(busyText);
  const answer = await ask(type, { tabId: await targetTab(), ...extra });
  setBusy(false);
  if (!answer || !answer.ok) {
    say(answer ? answer.error : 'The extension did not answer. Close and reopen this panel.', true);
    return null;
  }
  say('');
  return answer.result;
}

const ctx = {
  get assistant() { return state.assistant; },
  drafts: state.drafts,
  answer: async (answers, source) => {
    const application = await run('answer', 'Filling…', { answers, source });
    if (application) { Object.keys(answers).forEach((id) => state.drafts.delete(id)); show(application); }
  },
  draft: async (fieldId) => {
    setBusy(true);
    say('Asking the assistant for a draft…');
    const answer = await ask('draft', { tabId: await targetTab(), fieldId });
    setBusy(false);
    say('');
    state.drafts.set(fieldId, answer && answer.ok ? answer.result : { problem: answer ? answer.error : 'The extension did not answer.' });
    show(state.application);
  },
};

function show(application) {
  state.application = application;
  const rows = [...application.report].sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status) || b.required - a.required);
  const open = rows.filter((row) => row.status === 'check' || row.status === 'blank');
  const ready = open.filter((row) => row.proposal && !row.proposal.look_first);
  $('results').hidden = false;
  $('results-title').textContent = open.length ? `${open.length} left for you` : 'Everything the app knows is filled';
  $('results-sub').textContent = `${rows.filter((row) => row.status === 'filled').length} filled · ${rows.length} fields read.`
    + (open.length ? ' Answer them here, or type on the page: your answers are saved as you go.' : '');
  const askable = open.filter((row) => ASKABLE.includes(row.kind));
  $('ai').hidden = !state.assistant || !askable.length;
  $('suggest').textContent = open.some((row) => row.proposal) ? 'Ask the assistant again'
    : `Suggest answers for ${askable.length} blank ${askable.length === 1 ? 'field' : 'fields'} with AI`;
  $('accept').hidden = !ready.length;
  $('accept').textContent = `Accept ${ready.length} copied from your information`;
  $('accept').onclick = () => ctx.answer(Object.fromEntries(ready.map((row) => [row.field_id, row.proposal.value])), 'accepted');
  if (state.assistant) {
    $('ai-note').textContent = `AI buttons send the blank questions, your profile, work history, résumé text, saved answers and this job’s posting to ${state.assistant.label}${state.assistant.kind === 'ollama' ? ', which runs on your own computer' : ''}. Nothing is filled until you accept it.`;
  }
  $('rows').replaceChildren(...rows.map((row) => renderRow(row, ctx)));
}

async function refreshStatus() {
  const answer = await ask('status');
  const status = answer && answer.ok ? answer.result : { running: false };
  state.assistant = status.running ? status.assistant : null;
  $('connection').textContent = status.running
    ? `Connected to the app${state.assistant ? ` · AI: ${state.assistant.label}` : ''}` : 'The Get a job app is not running';
  $('fill').disabled = !status.running;
  if (!status.running) say('Open the Get a job app on this computer, then come back here.', true);
  const { port, offerOnPage } = await chrome.storage.local.get(['port', 'offerOnPage']);
  $('port').value = port || '';
  $('offer').checked = offerOnPage !== false;
}

$('offer').addEventListener('change', () => chrome.storage.local.set({ offerOnPage: $('offer').checked }));

$('fill').addEventListener('click', async () => { state.drafts.clear(); const app = await run('fill', 'Filling this page…'); if (app) show(app); });
$('learn').addEventListener('click', async () => {
  const result = await run('learn', 'Reading what you typed…');
  if (!result) return;
  show(result.application);
  say(result.learned ? `Saved ${result.learned} ${result.learned === 1 ? 'answer' : 'answers'} for next time.`
    : 'Nothing new to save: the fields left for you are still empty.');
});
$('suggest').addEventListener('click', async () => {
  const result = await run('suggest', 'Asking the assistant. This can take a minute…');
  if (!result) return;
  show(result.application);
  say(result.proposed ? `The assistant suggested answers for ${result.proposed} of ${result.asked} blank fields. Check them below.`
    : 'The assistant found nothing in your saved information for the blank fields.');
});
$('save-port').addEventListener('click', async () => {
  const port = Number($('port').value);
  await chrome.storage.local.set({ port: port > 0 && port < 65536 ? port : null });
  await refreshStatus();
});
$('open-app').addEventListener('click', async () => {
  const answer = await ask('address');
  if (answer && answer.ok) chrome.tabs.create({ url: `${answer.result}/` });
});
refreshStatus();
