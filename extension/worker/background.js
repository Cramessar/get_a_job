// The extension's background worker: opens the side panel, and does what the panel asks.
import { appAddress, appStatus } from './app_client.js';
import { answerTab, draftField, suggestTab } from './ai_actions.js';
import { fillTab, learnTab } from './tab_actions.js';

if (chrome.sidePanel) {
  chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch(() => {});
} else {
  chrome.action.setPopup({ popup: 'panel/sidepanel.html' });  // browsers without a side panel (Opera) get a popup
}

const handlers = {
  status: () => appStatus(),
  fill: ({ tabId }) => fillTab(tabId),
  learn: ({ tabId }) => learnTab(tabId),
  address: () => appAddress(),
  suggest: ({ tabId }) => suggestTab(tabId),
  draft: ({ tabId, fieldId }) => draftField(tabId, fieldId),
  answer: ({ tabId, answers, source }) => answerTab(tabId, answers, source),
};

chrome.runtime.onMessage.addListener((message, _sender, reply) => {
  const handler = handlers[message.type];
  if (!handler) return false;
  handler(message).then((result) => reply({ ok: true, result }), (error) => reply({ ok: false, error: error.message }));
  return true;  // the reply comes later
});

self.gaj = { fillTab, learnTab, appStatus, suggestTab, draftField, answerTab };  // reached by the extension's own tests
