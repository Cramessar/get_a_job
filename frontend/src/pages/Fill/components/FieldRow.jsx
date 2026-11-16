import { useState } from 'react';
import DraftNotes from './DraftNotes.jsx';
import ProposalNote from './ProposalNote.jsx';

// One field from the page. Blank and flagged fields get a box to answer them from here.
export default function FieldRow({ row, status, busy, canFill, onAnswer, assistant, onDraft, onAccept }) {
  const [text, setText] = useState('');
  const [draft, setDraft] = useState(null); // the assistant's last draft for this field, or { problem }
  const [drafting, setDrafting] = useState(false);
  const needsYou = row.status === 'blank' || row.status === 'check';
  const answerable = needsYou && canFill && row.kind !== 'file';
  // A known profile fact (phone, GitHub URL) is yours to give, so no draft is offered for it.
  const written = (row.kind === 'text' || row.kind === 'textarea') && !row.profile_key;
  const submit = (event) => { event.preventDefault(); onAnswer(row.field_id, text); };
  const askForDraft = async () => {
    setDrafting(true);
    try {
      const result = await onDraft(row.field_id);
      setDraft(result);
      if (result.answer) setText(result.answer); // into the box to read and edit, not onto the page
    } catch (problem) {
      setDraft({ problem: problem.message });
    } finally {
      setDrafting(false);
    }
  };
  return (
    <tr>
      <td>
        {row.label}
        {row.required && <span className="gj-note"> (required)</span>}
      </td>
      <td>
        <span className={`gj-status ${status.tone}`}><span aria-hidden="true">{status.icon}</span> {status.words}</span>
        {row.note && <p className="gj-note">{row.note}</p>}
      </td>
      <td>
        {row.value && <div className="gj-value">{row.value}</div>}
        {row.suggestion && (
          <p className="gj-note">
            Saved for “{row.suggestion.question}”: {row.suggestion.answer}{' '}
            {answerable && <button className="gj-btn ghost" disabled={busy} onClick={() => onAnswer(row.field_id, row.suggestion.answer)}>Use it here</button>}
          </p>
        )}
        {answerable && row.proposal && <ProposalNote proposal={row.proposal} busy={busy} onUse={() => onAccept([row.field_id])} onEdit={() => setText(row.proposal.value)} />}
        {answerable && (
          <form className="gj-row" onSubmit={submit}>
            {row.kind === 'textarea' || text.length > 80
              ? <textarea className="gj-input" style={{ flex: '1 1 100%' }} rows={5} aria-label={`Answer for ${row.label}`} placeholder="Your answer"
                  value={text} onChange={(event) => setText(event.target.value)} required />
              : <input className="gj-input" style={{ flex: '1 1 140px' }} aria-label={`Answer for ${row.label}`} placeholder="Your answer"
                  value={text} onChange={(event) => setText(event.target.value)} required />}
            <button className="gj-btn ghost" disabled={busy}>Fill and save</button>
            {assistant && written && (
              <button type="button" className="gj-btn ghost" disabled={busy || drafting} onClick={askForDraft}>{drafting ? 'Drafting…' : 'Draft with AI'}</button>
            )}
          </form>
        )}
        {draft && <DraftNotes draft={draft} />}
      </td>
      <td>{row.source || '–'}</td>
    </tr>
  );
}
