import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router';
import Banner from '../../components/feedback/Banner.jsx';
import Icon from '../../components/layout/Icon.jsx';
import ResumeImport from '../../components/resume/ResumeImport.jsx';
import ExtensionCard from '../../components/extension/ExtensionCard.jsx';
import SetupAnswers from './SetupAnswers.jsx';
import SetupExperience from './SetupExperience.jsx';
import SetupFacts from './SetupFacts.jsx';
import SetupReview from './SetupReview.jsx';
import { STEPS } from './setupSteps.js';
import { useSetup } from './useSetup.js';

export default function GettingStartedPage() {
  const state = useSetup();
  const navigate = useNavigate();
  const [pending, setPending] = useState(false);
  const active = state.data?.setup.current_step;
  useEffect(() => {
    if (!pending) return;
    const warn = (event) => { event.preventDefault(); event.returnValue = ''; };
    const leave = (event) => {
      const link = event.target.closest('a[href]');
      if (link && new URL(link.href).pathname !== window.location.pathname
          && !window.confirm('You have unsaved changes. Leave this step and discard them?')) {
        event.preventDefault(); event.stopPropagation();
      }
    };
    window.addEventListener('beforeunload', warn);
    document.addEventListener('click', leave, true);
    return () => { window.removeEventListener('beforeunload', warn); document.removeEventListener('click', leave, true); };
  }, [pending]);
  if (!state.data) return <><h1>Getting started</h1><p>Loading your saved progress…</p><Banner kind="warn">{state.error}</Banner></>;
  const { data, busy } = state;
  const step = STEPS.find((item) => item.key === active) || STEPS[0];
  const index = STEPS.indexOf(step);
  const reviewed = Object.values(data.setup.steps).filter((value) => value === 'reviewed').length;
  const next = async (status = 'reviewed', action) => {
    const saved = await state.advance(status, action);
    if (saved) { setPending(false); window.scrollTo({ top: 0 }); }
    return saved;
  };
  const move = async (key) => { if (!pending && await state.move(key)) window.scrollTo({ top: 0 }); };
  return <>
    <header className="gj-setup-hero"><div><p className="gj-eyebrow">GETTING STARTED · YOUR APPLICATION ESSENTIALS</p>
      <h1>A little prep.<br /><em>A lot less repeat.</em></h1>
      <p className="gj-lede">Build your profile once. Bring your experience, fill in the gaps, and make your next application easier.</p></div>
      <div className="gj-setup-progress"><span>{reviewed}<small> / {STEPS.length}</small></span><p>steps reviewed</p>
        <progress value={reviewed} max={STEPS.length} aria-label={`${reviewed} of ${STEPS.length} setup steps reviewed`} /><p className="gj-note">Save a step. Pick up anytime.</p></div>
    </header>
    <Banner kind="warn">{state.error}</Banner>
    <div className="gj-setup-layout">
      <nav className="gj-setup-steps" aria-label="Getting started steps">{STEPS.map((item, i) => (
        <button key={item.key} disabled={busy || pending} aria-current={item.key === active ? 'step' : undefined}
          onClick={() => move(item.key)}><span className="gj-step-number">{data.setup.steps[item.key] === 'reviewed' ? <Icon name="check" /> : `0${i + 1}`}</span>
          <span><strong>{item.label}</strong><small>{data.setup.steps[item.key] === 'skipped' ? 'Skipped · revisit anytime' : item.note}</small></span></button>
      ))}<Link className="gj-setup-apply" to="/fill" onClick={(event) => { if (pending) event.preventDefault(); }}>Already prepared? Go to Apply <Icon name="arrow" /></Link></nav>
      <section className="sx-sheet gj-setup-panel" aria-labelledby="setup-step-title" key={step.key}>
        <div className="gj-setup-step-heading"><p className="gj-eyebrow">STEP {index + 1} OF {STEPS.length}</p><h2 id="setup-step-title">{step.label}</h2></div>
        {active === 'resume' && <ResumeImport documents={data.documents} onUploaded={state.refresh} onImported={state.refresh} onPendingChange={setPending} />}
        {['basics', 'preferences'].includes(active) && <SetupFacts profile={data.profile} busy={busy} onContinue={next} onPendingChange={setPending}
          groups={active === 'basics' ? ['Contact', 'Address', 'Links'] : ['Work', 'Work eligibility', 'Preferences']} />}
        {active === 'experience' && <SetupExperience profile={data.profile} busy={busy} mutate={state.mutate} onPendingChange={setPending} />}
        {active === 'answers' && <SetupAnswers answers={data.answers} busy={busy} mutate={state.mutate} onPendingChange={setPending} />}
        {active === 'browser' && <ExtensionCard compact />}
        {active === 'review' && <SetupReview data={data} busy={busy} onMove={move} onFinish={async () => { if (await next()) navigate('/fill'); }} />}
        {pending && <p className="gj-note" role="status">Save or finish reviewing your changes before moving to another step.</p>}
        <div className="gj-setup-bottom">
          {index > 0 && <button className="gj-btn ghost" disabled={busy || pending} onClick={() => move(STEPS[index - 1].key)}>Back</button>}
          {!['basics', 'preferences', 'review'].includes(active) && <button className="gj-btn" disabled={busy || pending} onClick={() => next()}>Continue <Icon name="arrow" /></button>}
          {active !== 'review' && <button className="gj-text-button" disabled={busy || pending} onClick={() => next('skipped')}>Skip for now</button>}
        </div>
      </section>
    </div>
  </>;
}
