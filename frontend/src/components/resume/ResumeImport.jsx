import { useEffect, useRef, useState } from 'react';
import { readAssistant } from '../../api/assistant.api.js';
import { importResume, previewResume, readResumeWithAssistant, uploadResume } from '../../api/resume.api.js';
import Banner from '../feedback/Banner.jsx';
import Icon from '../layout/Icon.jsx';
import ResumeReview from './ResumeReview.jsx';

export default function ResumeImport({ documents = [], onImported, onUploaded, onPendingChange }) {
  const picker = useRef(null);
  const [preview, setPreview] = useState(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [selected, setSelected] = useState('');
  const [documentId, setDocumentId] = useState(null); // the résumé now on the review screen
  const [assistant, setAssistant] = useState(null); // the AI assistant in use, if one is set up
  useEffect(() => { readAssistant().then((summary) => setAssistant(summary.in_use)).catch(() => setAssistant(null)); }, []);
  const resumes = documents.filter((row) => row.kind === 'resume');
  const run = async (action) => {
    setBusy(true); setError(''); setMessage(''); onPendingChange?.(true);
    try { await action(); } catch (problem) { setError(problem.message); }
    finally { setBusy(false); }
  };
  const review = (value) => { setPreview(value); onPendingChange?.(Boolean(value)); };
  const upload = (event) => {
    event.preventDefault();
    const file = picker.current.files[0];
    if (file) run(async () => {
      try {
        const result = await uploadResume(file);
        setDocumentId(result.document.id); review(result.preview); picker.current.value = '';
        await onUploaded?.();
      } catch (problem) { onPendingChange?.(false); throw problem; }
    });
  };
  const existing = () => run(async () => {
    try { setDocumentId(selected || resumes[0].id); review(await previewResume(selected || resumes[0].id)); }
    catch (problem) { onPendingChange?.(false); throw problem; }
  });
  // Replaces what is on the review screen with the assistant's reading. Still nothing is saved.
  const readAgain = () => run(async () => { review(await readResumeWithAssistant(documentId)); });
  const save = (draft) => run(async () => {
    const saved = await importResume(draft);
    review(null);
    setMessage(`Saved to profile. Added: ${saved.added.facts} contact details · ${saved.added.work_history} jobs · ${saved.added.education} education entries. Existing details were kept.`);
    await onImported?.();
  });
  return <section className="gj-resume-import" aria-label="Import a résumé">
    <Banner kind="warn">{error}</Banner><Banner>{message}</Banner>
    {!preview && <>
      <div className="gj-upload-intro"><span className="gj-setup-icon"><Icon name="documents" /></span>
        <h2>Start with what you already have.</h2>
        <p>Upload your résumé to prefill your contact details, jobs, dates, responsibilities, and education. You’ll review everything before it goes into your profile.</p>
      </div>
      <form className="gj-upload-form" onSubmit={upload}>
        <label className="gj-field"><span>Your résumé</span><input className="gj-input" type="file" ref={picker}
          accept=".pdf,.doc,.docx,.rtf,.txt,.md" required disabled={busy} /></label>
        <button className="gj-btn" disabled={busy}>{busy ? 'Reading résumé…' : 'Upload & review'}</button>
      </form>
      <p className="gj-note">Import PDF, DOCX, TXT, or Markdown · up to 15 MB · read locally. DOC and RTF files can be saved as attachments.</p>
      {resumes.length > 0 && <div className="gj-existing-resume">
        <label className="gj-field"><span>Or use a saved résumé</span><select className="gj-input" value={selected || resumes[0].id} onChange={(event) => setSelected(event.target.value)}>
          {resumes.map((row) => <option key={row.id} value={row.id}>{row.filename}{row.is_default ? ' · in use' : ''}</option>)}
        </select></label>
        <button type="button" className="gj-btn ghost" disabled={busy} onClick={existing}>Review saved résumé</button>
      </div>}
    </>}
    {preview && <ResumeReview key={preview.warnings.join('|')} preview={preview} busy={busy} assistant={documentId ? assistant : null} onReadAgain={readAgain} onSave={save} onCancel={() => {
      review(null); setMessage('Your file is saved. Add profile details manually, or import it later.');
    }} />}
  </section>;
}
