// The side panel: asks the background worker to fill or learn on the tab beside it, and shows what happened.
const $ = (id) => document.getElementById(id);
const STATUS = { check: ['warn', '!', 'Needs a look'], blank: ['quiet', '○', 'Left blank'], filled: ['ok', '✓', 'Filled'],
  kept: ['quiet', '–', 'Kept as it was'] };
const ORDER = ['check', 'blank', 'filled', 'kept'];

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

function showReport(application) {
  const rows = [...application.report].sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status) || b.required - a.required);
  const left = rows.filter((row) => row.status === 'check' || row.status === 'blank').length;
  $('results').hidden = false;
  $('results-title').textContent = left ? `${left} left for you` : 'Everything the app knows is filled';
  $('results-sub').textContent = `${rows.filter((row) => row.status === 'filled').length} filled · ${rows.length} fields read.`
    + (left ? ' Type the rest on the page, then press “Save what I typed”.' : '');
  $('rows').replaceChildren(...rows.map((row) => {
    const [tone, icon, words] = STATUS[row.status] || STATUS.blank;
    const item = document.createElement('li');
    const label = document.createElement('strong');
    label.textContent = row.label + (row.required ? ' (required)' : '');
    const status = document.createElement('span');
    status.className = `gp-status ${tone}`;
    status.textContent = `${icon} ${words}${row.value && row.status === 'filled' ? `: ${row.value}` : ''}`;
    item.append(label, status);
    if (row.note) {
      const note = document.createElement('span');
      note.className = 'gp-quiet';
      note.textContent = row.note;
      item.append(note);
    }
    return item;
  }));
}

async function run(type, busyText) {
  const buttons = [$('fill'), $('learn')];
  buttons.forEach((button) => { button.disabled = true; });
  say(busyText);
  const answer = await ask(type, { tabId: await targetTab() });
  buttons.forEach((button) => { button.disabled = false; });
  if (!answer || !answer.ok) return say(answer ? answer.error : 'The extension did not answer. Close and reopen this panel.', true);
  if (type === 'learn') {
    say(answer.result.learned ? `Saved ${answer.result.learned} ${answer.result.learned === 1 ? 'answer' : 'answers'} for next time.`
      : 'Nothing new to save: the fields left for you are still empty.');
    return showReport(answer.result.application);
  }
  say('');
  return showReport(answer.result);
}

async function refreshStatus() {
  const answer = await ask('status');
  const status = answer && answer.ok ? answer.result : { running: false };
  $('connection').textContent = status.running ? 'Connected to the app on this computer' : 'The Get a job app is not running';
  $('fill').disabled = !status.running;
  if (!status.running) say('Open the Get a job app on this computer, then come back here.', true);
  const { port } = await chrome.storage.local.get('port');
  $('port').value = port || '';
}

$('fill').addEventListener('click', () => run('fill', 'Filling this page…'));
$('learn').addEventListener('click', () => run('learn', 'Reading what you typed…'));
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
