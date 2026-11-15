import { useRef, useState } from 'react';
import { addDocument, makeDefaultDocument, readDocuments, removeDocument } from '../../api/documents.api.js';
import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import Sheet from '../../components/layout/Sheet.jsx';
import { friendlyDate } from '../../formatting/dates.format.js';
import { documentKind } from '../../formatting/labels.format.js';
import { useServerData } from '../../hooks/useServerData.js';

export default function DocumentsPage() {
  const { data: documents, error, busy, run } = useServerData(readDocuments);
  const [kind, setKind] = useState('resume');
  const picker = useRef(null);

  const upload = async (event) => {
    event.preventDefault();
    const file = picker.current.files[0];
    if (file && await run(() => addDocument(kind, file))) picker.current.value = '';
  };

  return (
    <>
      <PageHeader title="Documents">
        The résumé and cover letter files the app attaches to upload boxes. Files stay on this computer and are
        uploaded under the filename you gave them.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{error}</Banner>
        <Sheet title="Add a file" sub="PDF or Word files up to 15 MB.">
          <form className="gj-row" onSubmit={upload}>
            <label className="gj-field">
              <span>Kind</span>
              <select className="gj-input" value={kind} onChange={(event) => setKind(event.target.value)}>
                <option value="resume">Résumé</option>
                <option value="cover_letter">Cover letter</option>
              </select>
            </label>
            <label className="gj-field">
              <span>File</span>
              <input className="gj-input" type="file" ref={picker} accept=".pdf,.doc,.docx,.rtf,.txt" required />
            </label>
            <button className="gj-btn" disabled={busy}>Add file</button>
          </form>
        </Sheet>
        <Sheet title="Saved files" sub="The file marked “In use” is the one attached for its kind.">
          {documents && documents.length === 0 && (
            <p className="gj-empty">No files saved yet. Until you add a résumé, upload boxes are left empty and flagged.</p>
          )}
          {documents && documents.length > 0 && (
            <div className="gj-scroll">
              <table className="sx-table gj-stacked">
                <thead><tr><th>File</th><th>Kind</th><th>Added</th><th>Use</th><th><span className="gj-note">Actions</span></th></tr></thead>
                <tbody>
                  {documents.map((row) => (
                    <tr key={row.id}>
                      <td>{row.filename}</td>
                      <td>{documentKind(row.kind)}</td>
                      <td>{friendlyDate(row.uploaded_at)}</td>
                      <td>
                        {row.is_default
                          ? <span className="gj-status ok"><span aria-hidden="true">✓</span> In use</span>
                          : <button className="gj-btn ghost" disabled={busy} onClick={() => run(() => makeDefaultDocument(row.id))}>Use this one</button>}
                      </td>
                      <td><button className="gj-btn ghost" disabled={busy} onClick={() => run(() => removeDocument(row.id))}>Delete</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Sheet>
      </div>
    </>
  );
}
