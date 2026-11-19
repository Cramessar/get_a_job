// Reading, filling and learning on one browser tab. The page scripts run in the tab; the decisions come from the app.
import { documentFile, hello, post } from './app_client.js';

// Frames that never hold the application form (robot checks, ads).
const NOT_A_FORM = /recaptcha|hcaptcha|captcha|googletagmanager|doubleclick/i;

async function formFrames(tabId) {
  const frames = (await chrome.webNavigation.getAllFrames({ tabId })) || [];
  return frames.filter((frame) => frame.frameId === 0 || (/^(https?:|about:srcdoc)/.test(frame.url) && !NOT_A_FORM.test(frame.url)));
}

async function inject(tabId, frameId, args) {
  const target = { tabId, frameIds: [frameId] };
  await chrome.scripting.executeScript({ target, files: ['page/page_scan.js', 'page/page_fill.js'] });
  return chrome.scripting.executeScript({ target, args, func: args.length === 1
    ? (rules) => window.__gajScan(rules)
    : (steps, files) => window.__gajFill(steps, files) });
}

export async function readTab(tabId) {
  const tab = await chrome.tabs.get(tabId);
  if (!/^https?:/.test(tab.url || '')) throw new Error('Open a job application in this tab first.');
  const rules = await hello();
  const fields = [];
  for (const frame of await formFrames(tabId)) {
    try {
      const [{ result }] = await inject(tabId, frame.frameId, [{ privateFields: rules.private_fields }]);
      (result || []).forEach((field) => fields.push({ ...field, frame_id: frame.frameId, frame_url: frame.url }));
    } catch {
      // A frame that went away or refused scripts holds nothing to fill.
    }
  }
  return { tab, fields };
}

export async function applicationFor(tabId) {
  const key = `tab-${tabId}`;
  return (await chrome.storage.session.get(key))[key] || null;
}

export async function fillTab(tabId) {
  const { tab, fields } = await readTab(tabId);
  if (!fields.length) throw new Error('No form fields were found on this page. Open the application form, then try again.');
  const plan = await post('/api/extension/plan', { url: tab.url, title: tab.title || '', fields,
    application_id: await applicationFor(tabId) });
  await chrome.storage.session.set({ [`tab-${tabId}`]: plan.application.id });
  const outcomes = await fillSteps(tabId, plan.steps);
  await watchTyping(tabId);
  return post('/api/extension/outcomes', { application_id: plan.application.id, outcomes });
}

// Types the given steps into the tab, frame by frame, attaching saved documents. Returns one outcome per step.
export async function fillSteps(tabId, steps) {
  const files = {};
  for (const step of steps.filter((s) => s.document)) {
    files[step.document.id] = await documentFile(step.document.id, step.document.filename).catch(() => null);
  }
  const outcomes = [];
  for (const frameId of new Set(steps.map((step) => step.frame_id))) {
    const here = steps.filter((step) => step.frame_id === frameId);
    const needed = Object.fromEntries(here.filter((s) => s.document).map((s) => [s.document.id, files[s.document.id]]));
    try {
      const [{ result }] = await inject(tabId, frameId, [here, needed]);
      outcomes.push(...result);
    } catch {
      here.forEach((step) => outcomes.push({ field_id: step.field_id, worked: false, note: 'This part of the page changed before it could be filled.' }));
    }
  }
  return outcomes;
}

// After a fill, answers the owner types on the page are saved without pressing anything (page/page_watch.js).
async function watchTyping(tabId) {
  for (const frame of await formFrames(tabId)) {
    await chrome.scripting.executeScript({ target: { tabId, frameIds: [frame.frameId] }, files: ['page/page_watch.js'] }).catch(() => {});
  }
}

export async function applicationOf(tabId) {
  const applicationId = await applicationFor(tabId);
  if (!applicationId) throw new Error('Press “Fill this page” first.');
  return applicationId;
}

export async function learnTab(tabId) {
  const applicationId = await applicationFor(tabId);
  if (!applicationId) throw new Error('Press “Fill this page” first, then type your answers on the page.');
  const { tab, fields } = await readTab(tabId);
  return post('/api/extension/learn', { application_id: applicationId, url: tab.url, fields });
}
