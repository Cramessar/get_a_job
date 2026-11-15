import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import Sheet from '../../components/layout/Sheet.jsx';
import FillActions from './components/FillActions.jsx';
import FillResults from './components/FillResults.jsx';
import OpenForm from './components/OpenForm.jsx';
import { useFillSession } from './useFillSession.js';

export default function FillPage() {
  const session = useFillSession();
  const { application } = session;
  return (
    <>
      <PageHeader title="Fill an application">
        Paste the address of an application. The app opens it in its browser window, fills what your profile and
        saved answers cover, and shows you every field. It never presses Submit: you do, after checking the page.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{session.error}</Banner>
        <Banner>{session.message}</Banner>
        {!application && <OpenForm busy={session.busy} onOpen={session.open} />}
        {application && (
          <>
            <FillActions session={session} />
            {application.report.length > 0
              ? <FillResults report={application.report} busy={Boolean(session.busy)} canFill={session.tabOpen} onAnswer={session.answer} />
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
