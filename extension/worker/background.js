// The extension's background worker: opens the side panel, answers it and the on-page card,
// and offers to fill as job application pages load.
import { answerTab, draftField, suggestTab } from './ai_actions.js';
import { appAddress, appStatus } from './app_client.js';
import { fillFromPage, offerOnPage, submittedFromPage, typedOnPage } from './page_events.js';
import { fillTab, learnTab } from './tab_actions.js';

if (chrome.sidePanel) {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch(() => {});
} else {
  chrome.action.setPopup({ popup: 'panel/sidepanel.html' });  // browsers without a side panel (Opera) get a popup
}

chrome.webNavigation.onCompleted.addListener(({ tabId, frameId, url }) => { if (frameId === 0) offerOnPage(tabId, url); });
// Single-page sites (Workday) change pages without loading a new one.
chrome.webNavigation.onHistoryStateUpdated.addListener(({ tabId, frameId, url }) => { if (frameId === 0) offerOnPage(tabId, url); });

const handlers = {
  status: () => appStatus(),
  fill: ({ tabId }) => fillTab(tabId),
  learn: ({ tabId }) => learnTab(tabId),
  address: () => appAddress(),
  suggest: ({ tabId }) => suggestTab(tabId),
  draft: ({ tabId, fieldId }) => draftField(tabId, fieldId),
  answer: ({ tabId, answers, source }) => answerTab(tabId, answers, source),
  // From the page itself: the tab is the one the message came from.
  'fill-from-page': (_message, sender) => fillFromPage(sender.tab.id),
  'submitted-from-page': (_message, sender) => submittedFromPage(sender.tab.id),
  typed: (_message, sender) => typedOnPage(sender.tab.id),
};

chrome.runtime.onMessage.addListener((message, sender, reply) => {
  const handler = handlers[message.type];
  if (!handler) return false;
  handler(message, sender).then((result) => reply({ ok: true, result }), (error) => reply({ ok: false, error: error.message }));
  return true;  // the reply comes later
});

self.gaj = { fillTab, learnTab, appStatus, suggestTab, draftField, answerTab };  // reached by the extension's own tests
