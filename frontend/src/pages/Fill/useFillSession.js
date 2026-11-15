import { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router';
import { changeApplication, readApplications } from '../../api/applications.api.js';
import { answerField, draftAnswer, fillPage, learnFromPage, openApplication, readOpenSessions, reopenApplication } from '../../api/fill.api.js';

// Holds the application being filled: its tracker row, whether its browser tab is open, and the actions.
export function useFillSession() {
  const [params, setParams] = useSearchParams();
  const [application, setApplication] = useState(null);
  const [tabOpen, setTabOpen] = useState(false);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const wantedId = Number(params.get('application')) || null;

  const run = useCallback(async (label, action) => {
    setBusy(label);
    setError('');
    setMessage('');
    try {
      return await action();
    } catch (problem) {
      setError(problem.message);
      if (problem.message.includes('tab is closed')) setTabOpen(false);
      return null;
    } finally {
      setBusy('');
    }
  }, []);

  useEffect(() => {
    if (!wantedId || (application && application.id === wantedId)) return;
    run('Loading', async () => {
      const [all, openIds] = await Promise.all([readApplications(), readOpenSessions()]);
      const found = all.applications.find((row) => row.id === wantedId);
      if (!found) throw new Error('That application is no longer in the tracker.');
      setApplication(found);
      setTabOpen(openIds.includes(wantedId));
    });
  }, [wantedId, application, run]);

  const show = (updated) => { if (updated) setApplication(updated); return updated; };
  const id = application ? application.id : null;
  return {
    application, tabOpen, busy, error, message,
    open: (url) => run('Opening the page', async () => {
      const opened = await openApplication(url);
      setApplication(opened);
      setTabOpen(true);
      setParams({ application: opened.id });
    }),
    reopen: () => run('Opening the page', async () => { show(await reopenApplication(id)); setTabOpen(true); }),
    fill: () => run('Filling the page', async () => show(await fillPage(id))),
    answer: (fieldId, text) => run('Filling the field', async () => show(await answerField(id, fieldId, text))),
    // A draft is only shown in the row for the owner to edit; it is not filled or saved here.
    draft: (fieldId) => draftAnswer(id, fieldId),
    learn: () => run('Reading the page', async () => {
      const updated = show(await learnFromPage(id));
      setMessage(updated.learned === 0
        ? 'Your recorded answers are up to date. New edits save automatically.'
        : `Saved ${updated.learned} ${updated.learned === 1 ? 'answer' : 'answers'} for next time.`);
    }),
    markSubmitted: () => run('Saving', async () => show(await changeApplication(id, { status: 'submitted' }))),
    startOver: () => { setApplication(null); setTabOpen(false); setParams({}); },
  };
}

