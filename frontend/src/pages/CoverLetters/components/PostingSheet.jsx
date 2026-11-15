import { useState } from 'react';
import TextField from '../../../components/forms/TextField.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

// Pick the application, supply its job posting, and start the writing.
export default function PostingSheet({ letters }) {
  const { applications, current, applicationId, busy, skill } = letters;
  const [posting, setPosting] = useState(current ? current.application.posting_text : '');
  const [notes, setNotes] = useState(current ? current.application.letter_notes : '');
  const working = Boolean(busy);
  const name = (row) => [row.role, row.company].filter(Boolean).join(' at ') || row.url;
  const submit = (event) => { event.preventDefault(); letters.write(posting, notes); };

  return (
    <Sheet title="Which job is the letter for?" sub="Applications come from the Apply tab. Open the posting there first if it is not in the list.">
      {applications.length === 0
        ? <p className="gj-empty">No applications yet. Open one from the Apply tab, then come back here.</p>
        : (
          <label className="gj-field">
            <span>Application</span>
            <select className="gj-input" value={applicationId || ''} onChange={(event) => letters.choose(event.target.value)}>
              <option value="">Choose an application</option>
              {applications.map((row) => <option key={row.id} value={row.id}>{name(row)}</option>)}
            </select>
          </label>
        )}
      {current && (
        <form className="gj-stack" style={{ marginTop: 'var(--s4)' }} onSubmit={submit}>
          <TextField label="Job posting text" type="area" rows={10} value={posting} onChange={setPosting} required
            placeholder="Paste the full posting here, or read it from the browser tab." />
          <TextField label="Anything to tell the writer for this letter (optional)" type="area" value={notes} onChange={setNotes}
            placeholder="For example: mention the Austin office, or answers to questions the writer asked." />
          <div className="gj-row">
            <button className="gj-btn" disabled={working || !skill.key_set}>{busy || (current.letter ? 'Write it again' : 'Write the letter')}</button>
            <button type="button" className="gj-btn ghost" disabled={working || !current.tab_open} onClick={letters.readFromTab}>Read the posting from the browser tab</button>
          </div>
          <p className="gj-note">
            {skill.stays_local
              ? `Writing uses ${skill.model} on your own computer. The posting, your notes, your résumé's text and the skill's career evidence do not leave it. `
              : `Writing sends the posting, your notes, your résumé's text and the skill's career evidence to ${skill.model || 'the AI assistant in use'}, and may cost a small amount per letter. `}
            {!current.tab_open && 'Reading from the browser tab needs the application open in the Apply tab.'}
          </p>
        </form>
      )}
    </Sheet>
  );
}

