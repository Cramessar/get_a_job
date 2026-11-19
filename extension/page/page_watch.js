// Runs in a page the extension filled. When the owner changes a field the app read, it asks for that page to be
// read again shortly afterwards, so answers they type themselves are saved without pressing anything.
// Only the owner's own typing counts (the extension's own filling does not), and nothing is read here.
(() => {
  if (window.__gajWatching) return;
  window.__gajWatching = true;
  let timer = null;
  const send = () => {
    clearTimeout(timer);
    timer = null;
    chrome.runtime.sendMessage({ type: 'typed' }).catch(() => {});
  };
  const later = () => { clearTimeout(timer); timer = setTimeout(send, 1200); };
  const onTaggedField = (event) => event.isTrusted
    && event.composedPath().some((node) => node instanceof Element && node.hasAttribute('data-gaj-field'));
  document.addEventListener('change', (event) => { if (onTaggedField(event)) later(); }, true);
  document.addEventListener('focusout', (event) => { if (onTaggedField(event)) later(); }, true);
  // Pressing Next can remove this page's fields, so a pending save is sent at once.
  document.addEventListener('pointerdown', (event) => {
    if (event.isTrusted && timer && event.target.closest?.('button,a,input[type="submit"]')) send();
  }, true);
  window.addEventListener('pagehide', () => { if (timer) send(); });
})();
