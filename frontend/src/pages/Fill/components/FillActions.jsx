import { Link } from 'react-router';
import Sheet from '../../../components/layout/Sheet.jsx';
import { applicationStatus } from '../../../formatting/labels.format.js';

// The application being filled and the buttons that act on its browser tab.
export default function FillActions({ session }) {
  const { application, tabOpen, busy } = session;
  const name = [application.role, application.company].filter(Boolean).join(' at ') || application.url;
  const working = Boolean(busy);
  return (
    <Sheet title={name} sub={`${application.site ? `${application.site} form. ` : ''}Status: ${applicationStatus(application.status)}.`}>
      {tabOpen ? (
        <>
          <div className="gj-row">
            <button className="gj-btn" disabled={working} onClick={session.fill}>{busy || 'Fill this page'}</button>
            <button className="gj-btn ghost" disabled={working || application.report.length === 0} onClick={session.learn}>Save what I typed on the page</button>
            <button className="gj-btn ghost" disabled={working || application.status !== 'started'} onClick={session.markSubmitted}>I submitted it</button>
            <button className="gj-btn ghost" disabled={working} onClick={session.startOver}>Fill a different application</button>
          </div>
          <p className="gj-note">
            On an application with several pages, move to the next page in the browser window, then press “Fill this page” again.
            Sign-ins and “I am not a robot” checks are yours to do in that window.{' '}
            <Link to={`/cover-letters?application=${application.id}`}>Write a cover letter for this job</Link>.
          </p>
        </>
      ) : (
        <>
          <div className="gj-row">
            <button className="gj-btn" disabled={working} onClick={session.reopen}>{busy || 'Open the page again'}</button>
            <button className="gj-btn ghost" disabled={working || application.status !== 'started'} onClick={session.markSubmitted}>I submitted it</button>
            <button className="gj-btn ghost" disabled={working} onClick={session.startOver}>Fill a different application</button>
          </div>
          <p className="gj-note">This application's browser tab is not open. The results below are from the last fill.</p>
        </>
      )}
    </Sheet>
  );
}
