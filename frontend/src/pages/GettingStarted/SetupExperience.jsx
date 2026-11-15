import { addEntry, changeEntry, removeEntry } from '../../api/profile.api.js';
import EntryList from '../Profile/components/EntryList.jsx';
import { JOB_BOXES, SCHOOL_BOXES } from '../Profile/components/entryFields.js';
import { useRef } from 'react';

export default function SetupExperience({ profile, busy, mutate, onPendingChange }) {
  const pending = useRef({});
  const mark = (list, dirty) => { pending.current[list] = dirty; onPendingChange(Object.values(pending.current).some(Boolean)); };
  return <div className="gj-stack gj-setup-experience">
    <p className="gj-lede">Check titles, employers, dates, and responsibilities. Add any missing jobs or schools. No work history yet? You can continue without it.</p>
    {[['work_history', 'Work history', 'Add a job', JOB_BOXES], ['education', 'Education', 'Add a school', SCHOOL_BOXES]].map(([list, title, addLabel, boxes]) => (
      <EntryList key={list} title={title} sub="Use YYYY or YYYY-MM. Keep the precision you know; don’t guess a month."
        addLabel={addLabel} boxes={boxes} entries={profile[list]} busy={busy} onPendingChange={(dirty) => mark(list, dirty)}
        onSave={(values, id) => mutate(() => id ? changeEntry(list, id, values) : addEntry(list, values))}
        onDelete={(id) => mutate(() => removeEntry(list, id))} />
    ))}
  </div>;
}
