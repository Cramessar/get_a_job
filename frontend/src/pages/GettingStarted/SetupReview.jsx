import Icon from '../../components/layout/Icon.jsx';

export default function SetupReview({ data, busy, onMove, onFinish }) {
  const { profile, documents, answers, setup } = data;
  const missing = [['first_name', 'first name'], ['last_name', 'last name'], ['email', 'email'], ['phone', 'phone']]
    .filter(([key]) => !profile.facts[key]).map(([, label]) => label);
  const rows = [
    ['resume', 'Résumé', documents.find((row) => row.kind === 'resume' && row.is_default)?.filename || 'No résumé attachment saved'],
    ['basics', 'About you', missing.length ? `Still empty: ${missing.join(', ')}` : 'Name, email, and phone saved'],
    ['experience', 'Experience', `${profile.work_history.length} jobs · ${profile.education.length} education entries`],
    ['preferences', 'Application details', `${profile.catalog.filter((box) => ['Work', 'Work eligibility', 'Preferences'].includes(box.group) && profile.facts[box.key]).length} details saved`],
    ['answers', 'Reusable answers', `${answers.length} saved ${answers.length === 1 ? 'answer' : 'answers'}`],
  ];
  return <div className="gj-setup-review">
    <span className="gj-setup-icon"><Icon name="check" /></span><h2>Your story, ready to reuse.</h2>
    <p className="gj-lede">Here’s what’s actually saved. You can start with an incomplete profile; missing information will be left for you to answer.</p>
    <div className="gj-review-list">{rows.map(([step, label, value]) => <div key={step}>
      <div><strong>{label}</strong><p>{value}</p><span className="gj-note">{setup.steps[step] === 'reviewed' ? 'Reviewed' : setup.steps[step] === 'skipped' ? 'Skipped for now' : 'Not reviewed yet'}</span></div>
      <button className="gj-btn ghost" disabled={busy} onClick={() => onMove(step)}>Review</button>
    </div>)}</div>
    <div className="gj-setup-actions"><p className="gj-note">Review every filled application. You always make the final submission.</p>
      <button className="gj-btn" disabled={busy} onClick={onFinish}>Go to Apply <Icon name="arrow" /></button></div>
  </div>;
}
