import { useState } from 'react';
import TextField from '../../../components/forms/TextField.jsx';
import Icon from '../../../components/layout/Icon.jsx';

// The original open action and validation, presented as the first step.
export default function OpenForm({ busy, onOpen, inContainer }) {
  const [url, setUrl] = useState('');
  const submit = (event) => { event.preventDefault(); onOpen(url); };
  return (
    <section className="gj-start-sheet" aria-labelledby="start-title">
      <div className="gj-start-main">
        <div className="gj-section-heading"><span className="gj-eyebrow">LET’S GET STARTED</span><span className="gj-step-tag">01 / OPEN</span></div>
        <h2 id="start-title">Found something good?</h2>
        <p className="gj-lede">Paste the application link. We’ll take it from there, together.</p>
        <form className="gj-open-form" onSubmit={submit}>
          <TextField label="Application link" type="url" placeholder="https://company.com/careers/your-next-role" value={url} onChange={setUrl} required autoComplete="url" />
          <button className="gj-btn" disabled={Boolean(busy)}>{busy || 'Open application'}<Icon name="arrow" /></button>
        </form>
        <p className="gj-note gj-browser-hint"><Icon name="link" />{inContainer ? 'The application opens in the browser view on this tab.' : 'The application opens in a separate browser window. It may appear behind this one.'}</p>
      </div>
      <aside className="gj-start-aside" aria-label="How it works">
        <p className="gj-eyebrow">YOU’RE IN THE DRIVER’S SEAT</p>
        <ol className="gj-steps">
          <li><span>1</span><div><strong>Open a possibility</strong><p>Choose the role you want.</p></div></li>
          <li><span>2</span><div><strong>Skip the repeat typing</strong><p>Fill from your saved details.</p></div></li>
          <li><span>3</span><div><strong>Give it your final look</strong><p>You review. You submit.</p></div></li>
        </ol>
      </aside>
    </section>
  );
}
