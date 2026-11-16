import Sheet from '../../../components/layout/Sheet.jsx';
import { countByStatus, FILL_ORDER, FILL_STATUS } from '../../../formatting/labels.format.js';
import FieldRow from './FieldRow.jsx';

// What the last fill did, field by field: the ones that need you first.
export default function FillResults({ report, busy, canFill, onAnswer, assistant, onDraft }) {
  const counts = countByStatus(report);
  const todo = counts.check + counts.blank;
  const rows = [...report].sort((a, b) => FILL_ORDER.indexOf(a.status) - FILL_ORDER.indexOf(b.status) || Number(b.required) - Number(a.required));
  return (
    <Sheet title="What happened to each field?" sub="Fields that need you come first. Type an answer here to fill the field and save it, or type directly in the application window. Your edits save automatically.">
      <div className="gj-kpis">
        <div className="sx-kpi">
          <div className="l">{todo > 0 && <span className="sx-sun" aria-hidden="true" />} Left for you</div>
          <div className="v">{todo}</div>
          <div className="n">{counts.check} need a look, {counts.blank} left blank</div>
        </div>
        <div className="sx-kpi"><div className="l">Filled</div><div className="v">{counts.filled}</div><div className="n">from your profile, answers and files</div></div>
        <div className="sx-kpi"><div className="l">Kept as it was</div><div className="v">{counts.kept}</div><div className="n">already had a value</div></div>
        <div className="sx-kpi"><div className="l">Fields read</div><div className="v">{report.length}</div><div className="n">on the page at the last fill</div></div>
      </div>
      <div className="gj-scroll">
        <table className="sx-table gj-stacked">
          <thead><tr><th>Field</th><th>Result</th><th>Value</th><th>Where it came from</th></tr></thead>
          <tbody>
            {rows.map((row) => <FieldRow key={row.field_id} row={row} status={FILL_STATUS[row.status]} busy={busy} canFill={canFill} onAnswer={onAnswer} assistant={assistant} onDraft={onDraft} />)}
          </tbody>
        </table>
      </div>
      {assistant && <p className="gj-note">“Draft with AI” sends the question, your profile, work history, résumé text, saved answers and this job’s posting to {assistant.label}{assistant.kind === 'ollama' ? ', which runs on your own computer' : ''}. A draft is only a suggestion: nothing is filled until you press “Fill and save”.</p>}
      <p className="gj-note">Password boxes and hidden fields are never read. Custom widgets the app cannot see are not listed, so check the page itself before you submit.</p>
    </Sheet>
  );
}

