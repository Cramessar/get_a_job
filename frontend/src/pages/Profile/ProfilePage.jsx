import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import EntryList from './components/EntryList.jsx';
import FactsSheet from './components/FactsSheet.jsx';
import { useProfile } from './useProfile.js';

const JOB_BOXES = [
  { key: 'company', label: 'Company' }, { key: 'title', label: 'Title' }, { key: 'location', label: 'Location' },
  { key: 'start_date', label: 'Start', type: 'month' }, { key: 'end_date', label: 'End', type: 'month' },
  { key: 'is_current', label: 'I work here now', type: 'tick' }, { key: 'description', label: 'What you did', type: 'area' },
];
const SCHOOL_BOXES = [
  { key: 'school', label: 'School' }, { key: 'degree', label: 'Degree' }, { key: 'field_of_study', label: 'Field of study' },
  { key: 'start_date', label: 'Start', type: 'month' }, { key: 'end_date', label: 'End or expected end', type: 'month' },
  { key: 'grade', label: 'Grade or GPA' },
];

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
