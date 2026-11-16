// The AI assistant and the owner's own answers, on one tab. The app checks every suggestion and draft;
// this only reads the page, asks the app, and types what the owner accepted.
import { post } from './app_client.js';
import { applicationOf, fillSteps, readTab } from './tab_actions.js';

export async function suggestTab(tabId) {
  const applicationId = await applicationOf(tabId);
  const { tab, fields } = await readTab(tabId);
  return post('/api/extension/suggest', { application_id: applicationId, url: tab.url, fields });
}

export async function draftField(tabId, fieldId) {
  const applicationId = await applicationOf(tabId);
  const { fields } = await readTab(tabId);
  const field = fields.find((item) => item.field_id === fieldId);
  if (!field) throw new Error('That field is no longer on the page. Press “Fill this page” again.');
  return post('/api/extension/draft', { application_id: applicationId, field });
}

// answers: field id -> value. source: "typed" for the owner's own words, "accepted" for an AI suggestion.
export async function answerTab(tabId, answers, source) {
  const applicationId = await applicationOf(tabId);
  const { tab, fields } = await readTab(tabId);
  const { steps, refused } = await post('/api/extension/answer', { application_id: applicationId, url: tab.url, fields, answers });
  const outcomes = await fillSteps(tabId, steps);
  Object.entries(refused).forEach(([fieldId, note]) => outcomes.push({ field_id: fieldId, worked: false, note }));
  return post('/api/extension/outcomes', { application_id: applicationId, outcomes, answered: answers, source, url: tab.url, fields });
}
