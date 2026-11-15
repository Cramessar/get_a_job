import { useState } from 'react';
import { readAnswers, removeAnswer, saveAnswer, updateAnswer } from '../../api/answers.api.js';
import Banner from '../../components/feedback/Banner.jsx';
import TextField from '../../components/forms/TextField.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import Sheet from '../../components/layout/Sheet.jsx';
import { friendlyDate } from '../../formatting/dates.format.js';
import { useServerData } from '../../hooks/useServerData.js';

export default function AnswersPage() {
  const { data: answers, error, busy, run } = useServerData(readAnswers);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [editing, setEditing] = useState(null);
  const [editorOpen, setEditorOpen] = useState(false);

  const add = async (event) => {
    event.preventDefault();
    if (await run(() => editing ? updateAnswer(editing.id, question, answer) : saveAnswer(question, answer))) { setQuestion(''); setAnswer(''); setEditing(null); setEditorOpen(false); }
  };
  const edit = (row) => { setEditorOpen(true); setEditing(row); setQuestion(row.question); setAnswer(row.answer); window.scrollTo({ top: 0 }); };

  return (
    <>
      <PageHeader title="Answers">
        Answers you type or select in the application window are saved automatically. Matching questions reuse them;
        similar questions remain suggestions. Common personal details are saved in Profile.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{error}</Banner>
        {!editorOpen && <div className="gj-row"><p className="gj-note">{answers?.length || 0} saved answers · captured as you apply</p>
          <button className="gj-btn ghost" onClick={() => setEditorOpen(true)}>Add an answer manually</button></div>}
        {editorOpen && <Sheet title="Add or change an answer" sub="Saving a question you already have replaces its answer. For tick-box lists, separate choices with a semicolon.">
          <form className="gj-stack" style={{ marginTop: 0 }} onSubmit={add}>
            <TextField label="Question, as the form words it" value={question} onChange={setQuestion} required />
            <TextField label="Your answer" type="area" value={answer} onChange={setAnswer} required />
            {editing && <p className="gj-note">Editing an answer for {editing.scope ? `application #${editing.scope.split(':')[1]}` : 'matching questions across applications'}.
              Its reuse context will stay the same.</p>}
            <div className="gj-row"><button className="gj-btn" disabled={busy}>{editing ? 'Save changes' : 'Save answer'}</button>
              <button type="button" className="gj-btn ghost" onClick={() => { setEditing(null); setQuestion(''); setAnswer(''); setEditorOpen(false); }}>Cancel editing</button></div>
          </form>
        </Sheet>}
        <Sheet title="Saved answers" sub="See where each answer came from and where it can be reused. Repeated fields keep their own answers.">
          {answers && answers.length === 0 && (
            <p className="gj-empty">No answers saved yet. Type or choose answers in an open application; they will appear here automatically.</p>
          )}
          {answers && answers.length > 0 && (
            <div className="gj-scroll">
              <table className="sx-table gj-stacked">
                <thead><tr><th>Question</th><th>Answer</th><th>From / reuse</th><th>Changed</th><th><span className="gj-note">Actions</span></th></tr></thead>
                <tbody>
                  {answers.map((row) => (
                    <tr key={row.id}>
                      <td>{row.question}</td>
                      <td className="gj-value">{row.answer}</td>
                      <td>{row.source}<p className="gj-note">{row.scope ? `Application #${row.scope.split(':')[1]} only` : 'Across applications'}
                        {row.context_key ? ` · Entry ${row.context_key}` : ''}</p></td>
                      <td>{friendlyDate(row.updated_at)}</td>
                      <td>
                        <div className="gj-row">
                          <button className="gj-btn ghost" onClick={() => edit(row)}>Edit</button>
                          <button className="gj-btn ghost" disabled={busy} onClick={() => run(() => removeAnswer(row.id))}>Delete</button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Sheet>
      </div>
    </>
  );
}

