import { useState } from 'react';
import { saveAnswer } from '../../api/answers.api.js';
import TextField from '../../components/forms/TextField.jsx';

const prompts = ['Tell us about yourself.', 'What are your career goals?', 'Why are you looking for a new role?'];

export default function SetupAnswers({ answers, busy, mutate, onPendingChange }) {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const change = (setter) => (value) => { setter(value); onPendingChange(true); };
  const clear = () => { setQuestion(''); setAnswer(''); onPendingChange(false); };
  const save = async (event) => {
    event.preventDefault();
    if (await mutate(() => saveAnswer(question, answer))) clear();
  };
  return <div className="gj-setup-answers">
    <p className="gj-lede">Keep a few thoughtful answers ready. Exact question matches can be filled; similar questions are offered for review.</p>
    <p className="gj-eyebrow">Start with a prompt, or write your own</p>
    <div className="gj-answer-prompts">{prompts.map((prompt) => <button key={prompt} className="sx-chip" type="button" disabled={busy}
      onClick={() => change(setQuestion)(prompt)}>{prompt}</button>)}</div>
    <form className="gj-stack" onSubmit={save}>
      <TextField label="Question" value={question} onChange={change(setQuestion)} required />
      <TextField label="Your answer" type="area" value={answer} onChange={change(setAnswer)} required />
      <div className="gj-row"><button className="gj-btn" disabled={busy}>Save answer</button>
        {(question || answer) && <button type="button" className="gj-btn ghost" onClick={clear} disabled={busy}>Discard draft</button>}</div>
    </form>
    <p className="gj-note">Saving a question already in your answer bank replaces its answer.</p>
    <h3>{answers.length} saved {answers.length === 1 ? 'answer' : 'answers'}</h3>
    {answers.map((row) => <details className="gj-source" key={row.id}><summary>{row.question}</summary><p className="gj-value">{row.answer}</p></details>)}
    {!answers.length && <p className="gj-note">This step is optional. You can also save answers as you apply.</p>}
  </div>;
}
