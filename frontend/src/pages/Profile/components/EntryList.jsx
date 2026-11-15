import { useRef, useState } from 'react';
import Sheet from '../../../components/layout/Sheet.jsx';
import EntryFields from './EntryFields.jsx';

// A list of jobs or schools. Each entry is its own small form.
export default function EntryList({ title, sub, addLabel, boxes, entries, busy, onSave, onDelete, onPendingChange }) {
  const [adding, setAdding] = useState(false);
  const pending = useRef(new Set());
  const mark = (key, dirty) => {
    if (dirty) pending.current.add(key); else pending.current.delete(key);
    onPendingChange?.(pending.current.size > 0);
  };
  return (
    <Sheet title={title} sub={sub}>
      {entries.length === 0 && !adding && <p className="gj-empty">Nothing saved here yet.</p>}
      {entries.map((entry) => (
        <EntryForm key={entry.id} boxes={boxes} entry={entry} busy={busy} onSave={(values) => onSave(values, entry.id)}
          onDelete={() => onDelete(entry.id)} onDirty={(dirty) => mark(entry.id, dirty)} />
      ))}
      {adding && <EntryForm boxes={boxes} entry={{}} busy={busy} onDirty={(dirty) => mark('new', dirty)}
        onSave={async (values) => { const saved = await onSave(values); if (saved) setAdding(false); return saved; }}
        onDelete={() => { setAdding(false); return true; }} />}
      {!adding && <button className="gj-btn ghost" disabled={busy} onClick={() => { setAdding(true); mark('new', true); }}>{addLabel}</button>}
    </Sheet>
  );
}

function EntryForm({ boxes, entry, busy, onSave, onDelete, onDirty }) {
  const [values, setValues] = useState(entry);
  const [dirty, setDirty] = useState(!entry.id);
  const [saved, setSaved] = useState(false);
  const change = (next) => { setValues(next); setDirty(true); setSaved(false); onDirty?.(true); };
  const submit = async (event) => {
    event.preventDefault();
    if (await onSave(values)) { setDirty(false); setSaved(true); onDirty?.(false); }
  };
  return (
    <form className="gj-entry" onSubmit={submit}>
      <EntryFields boxes={boxes} values={values} onChange={change} />
      <div className="gj-row" style={{ marginTop: 'var(--s3)' }}>
        <button className="gj-btn" disabled={busy || !dirty}>Save</button>
        <button type="button" className="gj-btn ghost" disabled={busy} onClick={async () => { if (await onDelete()) onDirty?.(false); }}>{entry.id ? 'Delete' : 'Cancel'}</button>
        <span className="gj-note" role="status">{dirty ? 'Unsaved changes' : saved ? 'Saved' : ''}</span>
      </div>
    </form>
  );
}

