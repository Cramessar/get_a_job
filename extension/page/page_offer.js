// Runs on job application pages. Offers, in a small card in the corner, to fill a form it sees, and on a
// "thank you for applying" page, to mark the application submitted. It counts form fields and looks for that
// wording; nothing is read or sent until the owner presses a button. Never submits.
(() => {
  if (window.__gajOffer) return;
  const CONFIRMED = /thank you for (applying|your application|submitting)|application (has been |was )?(submitted|received)|we(’|')?ve received your application|we have received your application|successfully (submitted|applied)/i;
  const SKIP = ['hidden', 'password', 'submit', 'button', 'reset', 'image', 'search'];
  // The brand colours from docs/BRAND.md. The card lives inside the job site's page, which cannot load tokens.css.
  const STYLE = `
    :host { all: initial; }
    .card { --paper: #FFFEFA; --ink: #282F2C; --ink-2: #505B54; --line: rgba(40,47,44,.18); --button: #AD422D; --on-button: #FFFEFA;
      position: fixed; right: 20px; bottom: 20px; z-index: 2147483647; max-width: 300px; display: grid; gap: 8px;
      padding: 14px 16px; border: 1px solid var(--line); border-radius: 12px; background: var(--paper); color: var(--ink);
      box-shadow: 0 10px 30px rgba(0,0,0,.18); font: 14px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
    @media (prefers-color-scheme: dark) { .card { --paper: #222524; --ink: #F2F1E8; --ink-2: #C1C9BF; --line: rgba(242,241,232,.2);
      --button: #EB9B7E; --on-button: #251F1B; } }
    .top { display: flex; justify-content: space-between; align-items: center; gap: 12px; font-weight: 600; }
    .note { color: var(--ink-2); font-size: 13px; margin: 0; }
    .row { display: flex; gap: 8px; flex-wrap: wrap; }
    button { font: inherit; font-weight: 600; cursor: pointer; border-radius: 8px; padding: 8px 14px; border: 1px solid var(--button);
      background: var(--button); color: var(--on-button); }
    button.ghost { background: transparent; color: var(--ink); border-color: var(--line); font-weight: 500; }
    button.close { padding: 2px 8px; border: 0; background: transparent; color: var(--ink-2); font-size: 18px; line-height: 1; }
    button:disabled { opacity: .55; cursor: default; }`;
  let card = null;

  const fieldCount = () => [...document.querySelectorAll('input,select,textarea')]
    .filter((el) => !SKIP.includes((el.type || '').toLowerCase()) && !el.disabled && el.getClientRects().length).length;

  function show(title, note, buttons) {
    if (!card) {
      const host = document.createElement('div');
      host.id = 'get-a-job-offer';
      const root = host.attachShadow({ mode: 'open' });
      root.innerHTML = `<style>${STYLE}</style><div class="card" role="dialog" aria-label="Get a job"></div>`;
      document.documentElement.append(host);
      card = root.querySelector('.card');
    }
    card.replaceChildren();
    const top = document.createElement('div');
    top.className = 'top';
    const heading = document.createElement('span');
    heading.textContent = title;
    const close = document.createElement('button');
    close.className = 'close';
    close.setAttribute('aria-label', 'Close');
    close.textContent = '×';
    close.addEventListener('click', () => { card.getRootNode().host.remove(); card = null; });
    top.append(heading, close);
    const text = document.createElement('p');
    text.className = 'note';
    text.textContent = note;
    const row = document.createElement('div');
    row.className = 'row';
    buttons.forEach(([label, action, ghost]) => {
      const button = document.createElement('button');
      button.textContent = label;
      if (ghost) button.className = 'ghost';
      button.addEventListener('click', () => action(button));
      row.append(button);
    });
    card.append(top, text, ...(buttons.length ? [row] : []));
  }

  const ask = (type) => new Promise((done) => chrome.runtime.sendMessage({ type }, done));

  async function fill(button) {
    button.disabled = true;
    button.textContent = 'Filling…';
    const answer = await ask('fill-from-page');
    if (!answer || !answer.ok) {
      show('Get a job', answer ? answer.error : 'The extension did not answer. Try the Get a job icon in the toolbar.', []);
      return;
    }
    const { filled, left } = answer.result;
    show(`Filled ${filled} ${filled === 1 ? 'field' : 'fields'}`, left
      ? `${left} left for you. Answer them on the page (they are saved as you type), or click the Get a job icon for suggestions.`
      : 'Everything the app knows is filled. Check the page, then submit when you are ready.', []);
  }

  async function markSubmitted(button) {
    button.disabled = true;
    const answer = await ask('submitted-from-page');
    show('Get a job', answer && answer.ok ? 'Marked as submitted in your tracker. Good luck!' : (answer ? answer.error : 'The extension did not answer.'), []);
  }

  function offer(options) {
    if (options.continuing && CONFIRMED.test((document.body?.innerText || '').slice(0, 20000))) {
      show('Submitted?', 'This looks like a confirmation page. Mark this application as submitted in your Get a job tracker?',
        [['Mark as submitted', markSubmitted], ['Not yet', () => { card.getRootNode().host.remove(); card = null; }, true]]);
      return true;
    }
    if (fieldCount() >= 3 || options.formElsewhere) {
      show(options.continuing ? 'Next page?' : 'Application form found', 'Fill it from your saved Get a job profile. You check everything and submit yourself.',
        [['Fill with Get a job', fill]]);
      return true;
    }
    return false;
  }

  // Forms on many job sites appear a moment after the page loads, so keep looking for a little while.
  window.__gajOffer = (options) => {
    if (offer(options)) return;
    const watcher = new MutationObserver(() => { if (offer(options)) watcher.disconnect(); });
    watcher.observe(document.documentElement, { childList: true, subtree: true });
    setTimeout(() => watcher.disconnect(), 15000);
  };
})();
