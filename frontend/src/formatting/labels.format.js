// Words shown for the values the server stores.
export const FILL_STATUS = {
  check: { words: 'Needs a look', icon: '!', tone: 'warn' },
  blank: { words: 'Left blank', icon: '○', tone: 'quiet' },
  filled: { words: 'Filled', icon: '✓', tone: 'ok' },
  kept: { words: 'Kept as it was', icon: '–', tone: 'quiet' },
};
export const FILL_ORDER = ['check', 'blank', 'filled', 'kept'];

const APPLICATION_STATUS = {
  started: 'Started', submitted: 'Submitted', interviewing: 'Interviewing',
  offer: 'Offer', rejected: 'Rejected', withdrawn: 'Withdrawn',
};
export const applicationStatus = (value) => APPLICATION_STATUS[value] || value;

const DOCUMENT_KIND = { resume: 'Résumé', cover_letter: 'Cover letter' };
export const documentKind = (value) => DOCUMENT_KIND[value] || value;

export function countByStatus(report) {
  const counts = { check: 0, blank: 0, filled: 0, kept: 0 };
  report.forEach((row) => { counts[row.status] += 1; });
  return counts;
}
