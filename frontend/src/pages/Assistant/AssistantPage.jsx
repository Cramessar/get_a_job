import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import Sheet from '../../components/layout/Sheet.jsx';
import ConnectionCard from './components/ConnectionCard.jsx';
import { useAssistant } from './useAssistant.js';

export default function AssistantPage() {
  const assistant = useAssistant();
  const { summary } = assistant;
  const chosen = summary ? summary.in_use : null;
  return (
    <>
      <PageHeader title="AI assistant">
        Optional. Connect an AI assistant to write cover letters. Everything else in the app works without one.
        Set up as many as you like; the one marked “In use” does the work.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{assistant.error}</Banner>
        {summary && (
          <Sheet title={chosen ? `In use: ${chosen.label}${chosen.model ? ` · ${chosen.model}` : ''}` : 'No assistant is in use yet'}
            sub={chosen ? 'Change it any time by choosing another one below.' : 'Pick one below, fill in what it asks for, test it, then press “Use this one”.'}>
            <ul className="gj-plain-list">
              <li><strong>Not sure which?</strong> An API key from Anthropic or OpenAI is the quickest to set up and writes the best letters. It costs a small amount per letter.</li>
              <li><strong>Want it free and private?</strong> Ollama runs models on your own computer. Nothing leaves your machine, but letters take longer and small models fail the app’s checks more often.</li>
              <li><strong>What gets sent?</strong> When you ask for a letter: the job posting, your notes, your résumé’s text and your writing skill’s evidence go to the assistant in use. API keys are saved on this computer and never shown again.</li>
            </ul>
          </Sheet>
        )}
        {summary && summary.connections.map((connection) => (
          <ConnectionCard key={`${connection.kind}-${connection.model}-${connection.address}-${connection.key_set}`} connection={connection} assistant={assistant} />
        ))}
      </div>
    </>
  );
}
