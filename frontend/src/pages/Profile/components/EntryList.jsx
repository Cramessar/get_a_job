import { useState } from 'react';
import TextField from '../../../components/forms/TextField.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

// A list of jobs or schools. Each entry is its own small form.
export default function EntryList({ title, sub, addLabel, boxes, entries, busy, onSave, onDelete }) {
  const [adding, setAdding] = useState(false);
  return (
    <Sheet title={title} sub={sub}>
      {entries.length === 0 && !adding && <p className="gj-empty">Nothing saved here yet.</p>}
      {entries.map((entry) => (
        <EntryForm key={entry.id} boxes={boxes} entry={entry} busy={busy} onSave={(values) => onSave(values, entry.id)} onDelete={() => onDelete(entry.id)} />
      ))}
      {adding && <EntryForm boxes={boxes} entry={{}} busy={busy} onSave={async (values) => { if (await onSave(values)) setAdding(false); }} onDelete={() => setAdding(false)} />}
      {!adding && <button className="gj-btn ghost" onClick={() => setAdding(true)}>{addLabel}</button>}
    </Sheet>
  );
}

function EntryForm({ boxes, entry, busy, onSave, onDelete }) {
  const [values, setValues] = useState(entry);
  const set = (key) => (value) => setValues({ ...values, [key]: value });
  const submit = (event) => { event.preventDefault(); onSave(values); };
  return (
    <form className="gj-entry" onSubmit={submit}>
      <div className="gj-grid">
        {boxes.filter((box) => !['tick', 'area'].includes(box.type)).map((box) => (
          <TextField key={box.key} label={box.label} type={box.type || 'text'} value={values[box.key]} onChange={set(box.key)} />
        ))}
      </div>
      {boxes.filter((box) => box.type === 'tick').map((box) => (
        <label key={box.key} className="gj-row" style={{ alignItems: 'center', margin: 'var(--s3) 0' }}>
          <input type="checkbox" checked={Boolean(values[box.key])} onChange={(event) => set(box.key)(event.target.checked)} />
          {box.label}
        </label>
      ))}
      {boxes.filter((box) => box.type === 'area').map((box) => (
        <TextField key={box.key} label={box.label} type="area" value={values[box.key]} onChange={set(box.key)} />
      ))}
      <div className="gj-row" style={{ marginTop: 'var(--s3)' }}>
        <button className="gj-btn" disabled={busy}>Save</button>
        <button type="button" className="gj-btn ghost" disabled={busy} onClick={onDelete}>{entry.id ? 'Delete' : 'Cancel'}</button>
      </div>
    </form>
  );
}
