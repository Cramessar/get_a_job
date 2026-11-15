import { useState } from 'react';
import { readAnswers, removeAnswer, saveAnswer } from '../../api/answers.api.js';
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

  const add = async (event) => {
    event.preventDefault();
    if (await run(() => saveAnswer(question, answer))) { setQuestion(''); setAnswer(''); }
  };
  const edit = (row) => { setQuestion(row.question); setAnswer(row.answer); window.scrollTo({ top: 0 }); };

  return (
    <>
      <PageHeader title="Answers">
        Your answers to questions that applications ask in their own words. An answer is filled in only when a
        form asks the same question with the same wording; a similar question is shown as a suggestion instead.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{error}</Banner>
        <Sheet title="Add or change an answer" sub="Saving a question you already have replaces its answer. For tick-box lists, separate choices with a semicolon.">
          <form className="gj-stack" style={{ marginTop: 0 }} onSubmit={add}>
            <TextField label="Question, as the form words it" value={question} onChange={setQuestion} required />
            <TextField label="Your answer" type="area" value={answer} onChange={setAnswer} required />
            <div><button className="gj-btn" disabled={busy}>Save answer</button></div>
          </form>
        </Sheet>
        <Sheet title="Saved answers" sub="Answers the app learned from a page say where they came from.">
          {answers && answers.length === 0 && (
            <p className="gj-empty">No answers saved yet. Add one above, or fill an application and press “Save what I typed on the page”.</p>
          )}
          {answers && answers.length > 0 && (
            <div className="gj-scroll">
              <table className="sx-table gj-stacked">
                <thead><tr><th>Question</th><th>Answer</th><th>From</th><th>Changed</th><th><span className="gj-note">Actions</span></th></tr></thead>
                <tbody>
                  {answers.map((row) => (
                    <tr key={row.id}>
                      <td>{row.question}</td>
                      <td className="gj-value">{row.answer}</td>
                      <td>{row.source}</td>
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
