import { useEffect, useState } from 'react';
import { readDocuments } from '../../api/documents.api.js';
import { attachComputerFile, attachSavedFile, cancelUpload, readUploadRequest } from '../../api/uploads.api.js';

export function useBrowserUpload(applicationId) {
  const [pending, setPending] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [pollError, setPollError] = useState('');
  const [message, setMessage] = useState('');
  const requestId = pending?.request_id;

  useEffect(() => {
    let active = true, timer;
    const poll = async () => {
      try {
        const next = await readUploadRequest(applicationId);
        if (active) { setPending(next); setPollError(''); }
      } catch (problem) {
        if (active) { setPollError(problem.message); setPending(null); }
        if (problem.message.includes('tab is closed')) return;
      }
      if (active) timer = setTimeout(poll, 1200);
    };
    poll();
    return () => { active = false; clearTimeout(timer); };
  }, [applicationId]);

  useEffect(() => {
    if (!requestId) return;
    let active = true;
    setError(''); setMessage('');
    readDocuments().then((rows) => { if (active) setDocuments(rows); })
      .catch((problem) => { if (active) setError(problem.message); });
    return () => { active = false; };
  }, [requestId]);

  const run = async (action, cancelled = false) => {
    setBusy(true); setError('');
    try {
      const result = await action();
      setPending((current) => current?.request_id === requestId ? null : current);
      setMessage(cancelled ? 'File selection cancelled. Click the site’s upload button to try again.'
        : `Selected “${result.filename}” for the application. Check that the site accepts the attachment before continuing.`);
    } catch (problem) { setError(problem.message); }
    finally { setBusy(false); }
  };
  return { pending, documents, busy, error: error || pollError, message,
    saved: (id) => run(() => attachSavedFile(applicationId, requestId, id)),
    computer: (file) => run(() => attachComputerFile(applicationId, requestId, file)),
    cancel: () => run(() => cancelUpload(applicationId, requestId), true),
  };
}
