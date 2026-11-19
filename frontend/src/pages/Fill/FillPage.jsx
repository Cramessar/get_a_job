import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import Sheet from '../../components/layout/Sheet.jsx';
import { readAssistant } from '../../api/assistant.api.js';
import { readStatus } from '../../api/status.api.js';
import { useServerData } from '../../hooks/useServerData.js';
import ExtensionCard from '../../components/extension/ExtensionCard.jsx';
import BrowserView from './components/BrowserView.jsx';
import FillActions from './components/FillActions.jsx';
import LearningStatus from './components/LearningStatus.jsx';
import FillResults from './components/FillResults.jsx';
import OpenForm from './components/OpenForm.jsx';
import { Essentials, Welcome } from './components/Welcome.jsx';
import { useFillSession } from './useFillSession.js';

export default function FillPage() {
  const session = useFillSession();
  const { application } = session;
  const { data: status } = useServerData(readStatus);
  const { data: assistants } = useServerData(readAssistant);
  const viewPort = status ? status.browser_view_port : null;
  return (
    <>
      {application ? <PageHeader title="Review your application">
        Fill from your saved details, check every field, and submit when you’re ready. You’re in control of the final step.
      </PageHeader> : <Welcome />}
      <div className="gj-stack">
        <Banner kind="warn">{session.error}</Banner>
        <Banner>{session.message}</Banner>
        {!application && <>
          <ExtensionCard />
          <details className="gj-browser-choice">
            <summary>Or fill in the app’s own browser window</summary>
            <p className="gj-note">Useful for a quick try. Your password manager and “Sign in with Google” do not work in it.</p>
            <OpenForm busy={session.busy} onOpen={session.open} inContainer={Boolean(viewPort)} />
          </details>
          <Essentials />
        </>}
        {application && (
          <>
            <FillActions session={session} />
            {session.tabOpen && <LearningStatus key={application.id} applicationId={application.id} />}
            {viewPort && session.tabOpen && <BrowserView port={viewPort} applicationId={application.id} />}
            {application.report.length > 0
              ? <FillResults report={application.report} busy={Boolean(session.busy)} canFill={session.tabOpen} onAnswer={session.answer}
                assistant={assistants ? assistants.in_use : null} onDraft={session.draft}
                onPropose={session.propose} onAccept={session.accept} />
              : (
                <Sheet title="Nothing filled yet" sub="When the application form is showing in the browser window, press “Fill this page”.">
                  <p className="gj-empty">If the posting has an Apply button or a sign-in, do that in the browser window first.</p>
                </Sheet>
              )}
          </>
        )}
      </div>
    </>
  );
}

