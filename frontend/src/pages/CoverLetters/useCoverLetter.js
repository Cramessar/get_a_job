import { useCallback, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router';
import { readApplications } from '../../api/applications.api.js';
import { editLetter, readLetter, readPostingFromTab, saveLetterAsWord, savePosting, writeLetter } from '../../api/letters.api.js';
import { copySkillContact, readSkill, removeSkill, uploadSkill } from '../../api/skill.api.js';

// Holds the writing skill, the chosen application with its posting, and that application's latest letter.
export function useCoverLetter() {
  const [params, setParams] = useSearchParams();
  const [skill, setSkill] = useState(null);
  const [applications, setApplications] = useState([]);
  const [current, setCurrent] = useState(null); // { application, letter, tab_open }
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const applicationId = Number(params.get('application')) || null;

  const run = useCallback(async (label, action) => {
    setBusy(label);
    setError('');
    setMessage('');
    try {
      return await action();
    } catch (problem) {
      setError(problem.message);
      return null;
    } finally {
      setBusy('');
    }
  }, []);

  useEffect(() => {
    run('Loading', async () => {
      const [summary, tracker] = await Promise.all([readSkill(), readApplications()]);
      setSkill(summary);
      setApplications(tracker.applications);
    });
  }, [run]);

  useEffect(() => {
    setCurrent(null);
    if (applicationId) run('Loading', async () => setCurrent(await readLetter(applicationId)));
  }, [applicationId, run]);

  const setApplication = (application) => application && setCurrent((old) => ({ ...old, application }));
  const setLetter = (letter) => letter && setCurrent((old) => ({ ...old, letter }));
  return {
    skill, applications, current, applicationId, busy, error, message,
    choose: (id) => setParams(id ? { application: id } : {}),
    uploadSkill: (file) => run('Reading the skill', async () => setSkill(await uploadSkill(file))),
    removeSkill: () => run('Removing', async () => setSkill(await removeSkill())),
    copyContact: () => run('Copying', async () => {
      const { copied } = await copySkillContact();
      setMessage(copied.length ? `Filled ${copied.length} empty Profile boxes from the skill.` : 'Nothing to copy: those Profile boxes already have values.');
    }),
    readFromTab: () => run('Reading the page', async () => setApplication(await readPostingFromTab(applicationId))),
    write: (postingText, notes) => run('Writing the letter. This takes up to a minute', async () => {
      setApplication(await savePosting(applicationId, postingText, notes));
      setLetter(await writeLetter(applicationId));
    }),
    saveEdit: (letterId, letter) => run('Saving', async () => setLetter(await editLetter(letterId, letter))),
    saveWord: (letterId) => run('Making the Word file', async () => {
      setLetter(await saveLetterAsWord(letterId));
      setMessage('Saved. This letter is now the one attached to cover letter boxes for this application.');
    }),
  };
}
