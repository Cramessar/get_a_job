import { Link } from 'react-router';
import Banner from '../../../components/feedback/Banner.jsx';
import { useLearning } from '../useLearning.js';

export default function LearningStatus({ applicationId }) {
  const { status, error, busy, toggle } = useLearning(applicationId);
  return <section className="gj-learning" aria-label="Automatic answer saving">
    <div className="gj-row">
      <div className="gj-learning-copy">
        <strong>{status ? (status.enabled ? 'Learning as you go' : 'Automatic saving paused') : 'Connecting automatic saving…'}</strong>
        <p className="gj-note">Answers you type or choose in the application window save automatically.
          Personal details update <Link to="/profile">Profile</Link>; other responses appear in <Link to="/answers">Saved answers</Link>.</p>
      </div>
      <button className="gj-btn ghost" disabled={!status || busy} onClick={toggle}>
        {status?.enabled ? 'Pause saving' : 'Resume saving'}
      </button>
    </div>
    {status && <p className="gj-note" role="status" aria-live="polite">
      {!status.enabled ? 'Edits made while paused stay in the application window.' : status.pending ? 'Saving your latest answer…' : status.last
        ? `${status.saved} ${status.saved === 1 ? 'answer saved' : 'answers saved'} this session. Latest: “${status.last.question}” → ${status.last.destination}.${status.last.kept_profile ? ` Your Profile still says “${status.last.kept_profile}”; change it in Profile if this should apply everywhere.` : ''}`
        : 'Ready for your first answer. No extra save step needed.'}
    </p>}
    <p className="gj-note">Matching answers are reused with <strong>Fill this page</strong>. Employer- and role-specific responses stay with this application.
      Passwords and verification codes are never saved.</p>
    <Banner kind="warn">{error || status?.error}</Banner>
  </section>;
}
