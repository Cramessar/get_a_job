import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router';
import Banner from '../../../components/feedback/Banner.jsx';
import { useBrowserUpload } from '../useBrowserUpload.js';

export default function BrowserUpload({ applicationId }) {
  const upload = useBrowserUpload(applicationId);
  const heading = useRef(null);
  const [selected, setSelected] = useState('');
  const [computerFile, setComputerFile] = useState(null);
  const { pending, documents, busy } = upload;
  useEffect(() => {
    setSelected(''); setComputerFile(null);
    if (pending?.request_id) heading.current?.focus();
  }, [pending?.request_id]);
  const chosen = selected || documents.find((row) => row.kind === 'resume' && row.is_default)?.id || documents[0]?.id || '';
  const blocked = busy || pending?.existing_files.length > 0 || pending?.directory || pending?.disabled;
  return <section className={`gj-browser-upload${pending ? ' waiting' : ''}`} aria-label="Application file uploads">
    <Banner kind="warn">{upload.error}</Banner><Banner>{upload.message}</Banner>
    {!pending && <p className="gj-note"><strong>Uploading a résumé?</strong> Click the site’s Upload or Attach button below.
      Choose a saved file or a file from your computer here when it asks. The embedded browser cannot browse your computer’s folders.</p>}
    {pending && <>
      <h3 ref={heading} tabIndex="-1">Choose a file for this application</h3>
      <p><strong>{new URL(pending.url).hostname}</strong> is asking for “{pending.label}”.</p>
      {pending.accept && <p className="gj-note">The site accepts: {pending.accept}</p>}
      {pending.existing_files.length > 0 && <Banner kind="warn">This field already contains {pending.existing_files.join(', ')}. Remove it on the application page before choosing another.</Banner>}
      {(pending.directory || pending.disabled) && <Banner kind="warn">Use the site’s document upload control; this control cannot accept a single file.</Banner>}
      {documents.length > 0 ? <div className="gj-row gj-upload-choice">
        <label className="gj-field"><span>Saved document</span><select className="gj-input" value={chosen} disabled={blocked} onChange={(event) => setSelected(event.target.value)}>
          {documents.map((row) => <option key={row.id} value={row.id}>{row.filename} · {row.kind === 'resume' ? 'résumé' : 'cover letter'}{row.is_default ? ' · in use' : ''}</option>)}
        </select></label>
        <button className="gj-btn" disabled={blocked || !chosen} onClick={() => upload.saved(chosen)}>Use saved file</button>
      </div> : <p className="gj-note">No saved documents yet. Choose a file below, or add one in <Link to="/documents">Documents</Link>.</p>}
      <form className="gj-row gj-upload-choice" onSubmit={(event) => { event.preventDefault(); if (computerFile) upload.computer(computerFile); }}>
        <label className="gj-field"><span>Or choose from your computer</span><input key={pending.request_id} className="gj-input" type="file"
          accept={pending.accept || undefined} required disabled={blocked} onChange={(event) => setComputerFile(event.target.files[0] || null)} /></label>
        <button className="gj-btn ghost" disabled={blocked || !computerFile}>Send selected file</button>
      </form>
      <div className="gj-row"><button className="gj-text-button" disabled={busy} onClick={upload.cancel}>Cancel file selection</button>
        <span className="gj-note">Up to 15 MB. Choosing a file may upload it to this site immediately. The app never submits the application.</span></div>
    </>}
  </section>;
}
