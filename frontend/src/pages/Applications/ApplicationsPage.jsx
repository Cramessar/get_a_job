import { useNavigate } from 'react-router';
import { changeApplication, readApplications, removeApplication } from '../../api/applications.api.js';
import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import Sheet from '../../components/layout/Sheet.jsx';
import { friendlyDate } from '../../formatting/dates.format.js';
import { applicationStatus, countByStatus } from '../../formatting/labels.format.js';
import { useServerData } from '../../hooks/useServerData.js';

export default function ApplicationsPage() {
  const { data, setData, error, busy, run } = useServerData(readApplications);
  const navigate = useNavigate();
  const rows = data ? data.applications : null;

  const replace = (updated) => setData((old) => ({ ...old, applications: old.applications.map((row) => (row.id === updated.id ? updated : row)) }));
  const change = (id, changes) => run(() => changeApplication(id, changes), replace);
  const remove = (id) => run(() => removeApplication(id), () => setData((old) => ({ ...old, applications: old.applications.filter((row) => row.id !== id) })));
  const text = (row, key, label) => (
    <input className="gj-input" aria-label={label} placeholder={label} defaultValue={row[key]}
      onBlur={(event) => event.target.value !== row[key] && change(row.id, { [key]: event.target.value })} />
  );

  return (
    <>
      <PageHeader title="Applications">
        Every application you opened with the app. The app cannot see whether you pressed Submit, so the status
        changes only when you change it.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{error}</Banner>
        <Sheet title="Tracker" sub="Newest first. Company, role and notes save when you click away from the box.">
          {rows && rows.length === 0 && <p className="gj-empty">No applications yet. Open one from the Apply tab and it will appear here.</p>}
          {rows && rows.length > 0 && (
            <div className="gj-scroll">
              <table className="sx-table gj-stacked">
                <thead><tr><th>Company and role</th><th>Status</th><th>Opened</th><th>Last fill</th><th>Notes</th><th><span className="gj-note">Actions</span></th></tr></thead>
                <tbody>
                  {rows.map((row) => {
                    const counts = countByStatus(row.report);
                    return (
                      <tr key={row.id}>
                        <td>
                          <div className="gj-stack" style={{ gap: 'var(--s2)', marginTop: 0 }}>
                            {text(row, 'company', 'Company')}
                            {text(row, 'role', 'Role')}
                            <a href={row.url} target="_blank" rel="noreferrer">{row.site || 'Open posting'}</a>
                          </div>
                        </td>
                        <td>
                          <select className="gj-input" aria-label="Status" value={row.status} onChange={(event) => change(row.id, { status: event.target.value })}>
                            {data.statuses.map((status) => <option key={status} value={status}>{applicationStatus(status)}</option>)}
                          </select>
                          {row.submitted_at && <p className="gj-note">Submitted {friendlyDate(row.submitted_at)}</p>}
                        </td>
                        <td>{friendlyDate(row.created_at)}</td>
                        <td>
                          {row.report.length === 0 ? 'Not filled yet' : `${counts.filled} filled, ${counts.blank + counts.check} to do`}
                          {row.resume_filename && <p className="gj-note">Résumé: {row.resume_filename}</p>}
                        </td>
                        <td>{text(row, 'notes', 'Notes')}</td>
                        <td>
                          <div className="gj-row">
                            <button className="gj-btn ghost" onClick={() => navigate(`/fill?application=${row.id}`)}>Continue</button>
                            <button className="gj-btn ghost" onClick={() => navigate(`/cover-letters?application=${row.id}`)}>Cover letter</button>
                            <button className="gj-btn ghost" disabled={busy} onClick={() => remove(row.id)}>Delete</button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </Sheet>
      </div>
    </>
  );
}

