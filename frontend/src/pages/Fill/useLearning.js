import { useEffect, useState } from 'react';
import { changeLearning, readLearning } from '../../api/fill.api.js';

export function useLearning(applicationId) {
  const [status, setStatus] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let active = true, timer;
    const poll = async () => {
      try {
        const next = await readLearning(applicationId);
        if (active) { setStatus(next); setError(''); }
      } catch (problem) {
        if (active) setError(problem.message);
        if (problem.message.includes('tab is closed')) return;
      }
      if (active) timer = setTimeout(poll, 1500);
    };
    poll();
    return () => { active = false; clearTimeout(timer); };
  }, [applicationId]);
  const toggle = async () => {
    setBusy(true);
    try { setStatus(await changeLearning(applicationId, !status.enabled)); setError(''); }
    catch (problem) { setError(problem.message); }
    finally { setBusy(false); }
  };
  return { status, error, busy, toggle };
}
