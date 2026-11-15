import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import EntryList from './components/EntryList.jsx';
import FactsSheet from './components/FactsSheet.jsx';
import { useProfile } from './useProfile.js';
import { Link } from 'react-router';
import { JOB_BOXES, SCHOOL_BOXES } from './components/entryFields.js';

export default function ProfilePage() {
  const profile = useProfile();
  if (!profile.data) return <><PageHeader title="Profile">Loading your profile.</PageHeader><Banner kind="warn">{profile.error}</Banner></>;
  return (
    <>
      <PageHeader title="Profile">
        The facts about you that applications ask for again and again. Leave a box empty and the app leaves that
        field empty too; it never makes a value up.
      </PageHeader>
      <div className="gj-stack">
        <p className="gj-note">Have a résumé? <Link to="/getting-started">Import it and walk through your application essentials.</Link></p>
        <Banner kind="warn">{profile.error}</Banner>
        {profile.groups.map((group) => (
          <FactsSheet key={group.name} group={group} facts={profile.data.facts} busy={profile.busy} onSave={profile.saveFacts} />
        ))}
        <EntryList title="Work history" sub="“Current company” and “current title” come from the job marked as the one you work at now."
          addLabel="Add a job" boxes={JOB_BOXES} entries={profile.data.work_history} busy={profile.busy}
          onSave={(values, id) => profile.saveEntry('work_history', values, id)} onDelete={(id) => profile.deleteEntry('work_history', id)} />
        <EntryList title="Education" sub="“School” and “degree” questions use the entry with the latest start."
          addLabel="Add a school" boxes={SCHOOL_BOXES} entries={profile.data.education} busy={profile.busy}
          onSave={(values, id) => profile.saveEntry('education', values, id)} onDelete={(id) => profile.deleteEntry('education', id)} />
      </div>
    </>
  );
}

