import { useEffect, useState } from 'react';
import TextField from '../../../components/forms/TextField.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

const SUBS = {
  'Voluntary disclosures': 'Optional. Leave these empty and the app leaves those questions for you to answer each time.',
  'Work eligibility': 'Yes or no questions most applications ask. “Not saved” leaves them unanswered.',
};

// One group of profile boxes with its own Save button.
export default function FactsSheet({ group, facts, busy, onSave }) {
  const [draft, setDraft] = useState({});
  useEffect(() => { setDraft({}); }, [facts]);
  const changed = Object.keys(draft).length > 0;
  const save = (event) => { event.preventDefault(); onSave(draft); };

  return (
    <Sheet title={group.name} sub={SUBS[group.name]}>
      <form onSubmit={save}>
        <div className="gj-grid">
          {group.boxes.map((box) => (
            <TextField key={box.key} label={box.label} type={box.type === 'yesno' ? 'yesno' : 'text'}
              value={draft[box.key] ?? facts[box.key] ?? ''} onChange={(value) => setDraft({ ...draft, [box.key]: value })} />
          ))}
        </div>
        <div className="gj-row" style={{ marginTop: 'var(--s4)' }}>
          <button className="gj-btn" disabled={busy || !changed}>Save {group.name.toLowerCase()}</button>
          {changed && <span className="gj-note">You have changes that are not saved yet.</span>}
        </div>
      </form>
    </Sheet>
  );
}
