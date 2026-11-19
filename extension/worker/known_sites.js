// Sites that host job application forms. On these, the extension offers to fill a form it sees on the page.
// Elsewhere it waits to be asked from the toolbar. Only the page's own address is checked; nothing is sent.
const APPLICATION_SITES = [
  'greenhouse.io', 'lever.co', 'myworkdayjobs.com', 'myworkdaysite.com', 'ashbyhq.com', 'icims.com',
  'smartrecruiters.com', 'jobvite.com', 'bamboohr.com', 'taleo.net', 'successfactors.com', 'successfactors.eu',
  'workable.com', 'recruitee.com', 'breezy.hr', 'teamtailor.com', 'applytojob.com', 'paylocity.com',
  'ultipro.com', 'dayforcehcm.com', 'ats.rippling.com',
];

export function isApplicationSite(url) {
  let host;
  try { host = new URL(url).hostname.toLowerCase(); } catch { return false; }
  return APPLICATION_SITES.some((site) => host === site || host.endsWith(`.${site}`));
}
