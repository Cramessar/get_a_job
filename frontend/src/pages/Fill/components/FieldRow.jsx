import { useState } from 'react';

// One field from the page. Blank and flagged fields get a box to answer them from here.
export default function FieldRow({ row, status, busy, canFill, onAnswer }) {
  const [text, setText] = useState('');
  const needsYou = row.status === 'blank' || row.status === 'check';
  const answerable = needsYou && canFill && row.kind !== 'file';
  const submit = (event) => { event.preventDefault(); onAnswer(row.field_id, text); };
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
        {answerable && (
          <form className="gj-row" onSubmit={submit}>
            <input className="gj-input" style={{ flex: '1 1 140px' }} aria-label={`Answer for ${row.label}`} placeholder="Your answer"
              value={text} onChange={(event) => setText(event.target.value)} required />
            <button className="gj-btn ghost" disabled={busy}>Fill and save</button>
          </form>
        )}
      </td>
      <td>{row.source || '–'}</td>
    </tr>
  );
}
