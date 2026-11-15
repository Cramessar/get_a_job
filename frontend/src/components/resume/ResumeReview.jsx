import { useState } from 'react';
import TextField from '../forms/TextField.jsx';
import EntryFields from '../../pages/Profile/components/EntryFields.jsx';
import { JOB_BOXES, SCHOOL_BOXES } from '../../pages/Profile/components/entryFields.js';

const labels = { first_name: 'First name', last_name: 'Last name', email: 'Email', phone: 'Phone',
  city: 'City', state: 'State or province', postal_code: 'ZIP or postal code', linkedin: 'LinkedIn URL', github: 'GitHub URL' };

export default function ResumeReview({ preview, busy, assistant, onReadAgain, onSave, onCancel }) {
  const [draft, setDraft] = useState({ facts: preview.facts, work_history: preview.work_history, education: preview.education });
  const change = (list, index, values) => setDraft((old) => ({ ...old, [list]: old[list].map((row, i) => i === index ? values : row) }));
  const remove = (list, index) => setDraft((old) => ({ ...old, [list]: old[list].filter((_, i) => i !== index) }));
  const count = Object.keys(draft.facts).length + draft.work_history.length + draft.education.length;
  return <form className="gj-import-review" onSubmit={(event) => { event.preventDefault(); onSave(draft); }}>
    <div className="gj-section-heading"><h2>Review your résumé details</h2><span>NOT SAVED TO PROFILE YET</span></div>
    <p className="gj-lede">{draft.work_history.length} jobs · {draft.education.length} education entries. Check the details, edit anything that needs attention, and remove entries you don’t want.</p>
    <ul className="gj-import-notes">{preview.warnings.map((note) => <li key={note}>{note}</li>)}</ul>
    {assistant && <div className="gj-row">
      <button type="button" className="gj-btn ghost" disabled={busy} onClick={onReadAgain}>{busy ? 'Reading…' : 'Something misread? Read it again with the AI assistant'}</button>
      <p className="gj-note">Sends your résumé’s text to {assistant.label}{assistant.kind === 'ollama' ? ', which runs on your own computer' : ''}. It replaces what is on this screen; nothing is saved until you press “Save to profile”.</p>
    </div>}
    {Object.keys(draft.facts).length > 0 && <fieldset className="gj-import-block"><legend>Contact details</legend>
      <div className="gj-grid">{Object.entries(draft.facts).map(([key, value]) => <TextField key={key}
        label={`${labels[key] || key}${preview.existing_facts[key] ? ' · already saved' : ''}`}
        value={preview.existing_facts[key] || value} disabled={Boolean(preview.existing_facts[key])}
        onChange={(next) => setDraft({ ...draft, facts: { ...draft.facts, [key]: next } })} />)}</div>
      <p className="gj-note">Your existing profile values are kept. Change those in Profile if needed.</p>
    </fieldset>}
    {[['work_history', 'Job', JOB_BOXES], ['education', 'Education', SCHOOL_BOXES]].map(([list, title, boxes]) => (
      <div key={list}>{draft[list].map((entry, index) => <fieldset className="gj-import-block" key={`${list}-${index}`}>
        <legend>{title} {index + 1}{entry.company || entry.school ? ` · ${entry.company || entry.school}` : ''}</legend>
        <EntryFields boxes={boxes} values={entry} onChange={(values) => change(list, index, values)} />
        {entry.source && <details className="gj-source"><summary>Compare with résumé text</summary><pre>{entry.source}</pre></details>}
        <button type="button" className="gj-btn ghost" disabled={busy} onClick={() => remove(list, index)}>Remove this entry</button>
      </fieldset>)}</div>
    ))}
    {preview.source_text && <details className="gj-source"><summary>Full extracted résumé text</summary><pre>{preview.source_text}</pre></details>}
    <div className="gj-row">
      <button className="gj-btn" disabled={busy || !count}>{busy ? 'Saving…' : 'Save to profile'}</button>
      <button type="button" className="gj-btn ghost" disabled={busy} onClick={onCancel}>Keep file only</button>
    </div>
    <p className="gj-note">Existing details stay in place. Reimporting the same jobs won’t add duplicates.</p>
  </form>;
}
