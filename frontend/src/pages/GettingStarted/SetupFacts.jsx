import { useState } from 'react';
import TextField from '../../components/forms/TextField.jsx';
import { saveFacts } from '../../api/profile.api.js';

export default function SetupFacts({ profile, groups, busy, onContinue, onPendingChange }) {
  const [draft, setDraft] = useState({});
  const [disclosures, setDisclosures] = useState(false);
  const field = (box) => <TextField key={box.key} label={box.label} type={box.type === 'yesno' ? 'yesno' : 'text'}
    value={draft[box.key] ?? profile.facts[box.key] ?? ''} onChange={(value) => {
      setDraft({ ...draft, [box.key]: value }); onPendingChange(true);
    }} />;
  const submit = async (event) => {
    event.preventDefault();
    const result = await onContinue('reviewed', () => saveFacts(draft));
    if (result) onPendingChange(false);
  };
  return <form className="gj-setup-facts" onSubmit={submit}>
    <p className="gj-lede">{groups.includes('Contact')
      ? 'Confirm your contact information and add the details your résumé may not include. Each saved detail means less typing later.'
      : 'These answers come from you. Set the preferences you want reused, and leave anything that depends on the job blank.'}</p>
    {groups.map((group) => <fieldset className="gj-import-block" key={group}><legend>{group}</legend>
      <div className="gj-grid">{profile.catalog.filter((box) => box.group === group).map(field)}</div>
    </fieldset>)}
    {groups.includes('Preferences') && <details className="gj-source" open={disclosures} onToggle={(event) => setDisclosures(event.currentTarget.open)}>
      <summary>Voluntary disclosures · optional</summary>
      <p className="gj-note">Only save these if you want them reused. Leaving them blank is always an option.</p>
      <div className="gj-grid">{profile.catalog.filter((box) => box.group === 'Voluntary disclosures').map(field)}</div>
    </details>}
    <div className="gj-setup-actions"><p className="gj-note">Empty boxes stay empty on applications. Save what you’re comfortable sharing.</p>
      <button className="gj-btn" disabled={busy}>{busy ? 'Saving…' : 'Save & continue'}</button></div>
  </form>;
}
