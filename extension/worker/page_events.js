// What the extension does on its own as pages load, and what the on-page card and typing watcher ask for.
import { post } from './app_client.js';
import { isApplicationSite } from './known_sites.js';
import { applicationFor, fillTab, learnTab } from './tab_actions.js';

// Offer to fill on job application sites, and on every page of a tab already filling an application
// (the next page of a form, or its thank-you page). Turned off with the panel's setting.
export async function offerOnPage(tabId, url) {
  if (!/^https?:/.test(url)) return;
  const { offerOnPage: allowed } = await chrome.storage.local.get('offerOnPage');
  if (allowed === false) return;
  const continuing = Boolean(await applicationFor(tabId));
  const frames = (await chrome.webNavigation.getAllFrames({ tabId })) || [];
  const known = frames.some((frame) => isApplicationSite(frame.url));
  if (!known && !continuing) return;
  const target = { tabId, frameIds: [0] };
  try {
    await chrome.scripting.executeScript({ target, files: ['page/page_offer.js'] });
    await chrome.scripting.executeScript({ target, func: (options) => window.__gajOffer(options),
      args: [{ continuing, formElsewhere: known && !isApplicationSite(url) }] });
  } catch {
    // A page the extension may not touch (the browser's own pages): nothing to offer.
  }
}

export async function fillFromPage(tabId) {
  const application = await fillTab(tabId);
  chrome.sidePanel?.open({ tabId }).catch(() => {});  // shows the details when the browser allows it
  const rows = application.report;
  return { filled: rows.filter((row) => row.status === 'filled').length,
    left: rows.filter((row) => row.status === 'blank' || row.status === 'check').length };
}

export async function submittedFromPage(tabId) {
  const applicationId = await applicationFor(tabId);
  if (!applicationId) throw new Error('This tab is not filling an application.');
  return post('/api/extension/submitted', { application_id: applicationId });
}

// Many changes in a row become one save.
const pending = new Map();
export function typedOnPage(tabId) {
  clearTimeout(pending.get(tabId));
  pending.set(tabId, setTimeout(() => { pending.delete(tabId); learnTab(tabId).catch(() => {}); }, 300));
  return Promise.resolve({ saving: true });
}
