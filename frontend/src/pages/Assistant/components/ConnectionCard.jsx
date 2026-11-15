import { useState } from 'react';
import TextField from '../../../components/forms/TextField.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

// One kind of AI assistant: what it needs, a test button, and "Use this one".
export default function ConnectionCard({ connection, assistant }) {
  const [key, setKey] = useState('');
  const [model, setModel] = useState(connection.model);
  const [address, setAddress] = useState(connection.address);
  const working = Boolean(assistant.busy);
  const tested = assistant.tests[connection.kind];
  const models = tested ? tested.models : [];
  // A key box left empty keeps the saved key; only a typed key is sent.
  const values = { model, address: connection.address_editable ? address : '', ...(key ? { api_key: key } : {}) };
  const missing = connection.is_command && !connection.installed;
  const status = connection.in_use ? ['ok', '✓', 'In use'] : connection.ready ? ['quiet', '○', 'Ready'] : ['quiet', '–', 'Not set up'];

  return (
    <Sheet title={connection.label} sub={connection.about}>
      <p className={`gj-status ${status[0]}`}><span aria-hidden="true">{status[1]}</span> {status[2]}</p>
      {missing ? (
        <p className="gj-note">
          This tool was not found where the app runs. The Docker version cannot reach tools installed on your computer;
          start the app without Docker to use it, or pick another assistant.
        </p>
      ) : (
        <form className="gj-stack" onSubmit={(event) => { event.preventDefault(); assistant.save(connection.kind, values); }}>
          <div className="gj-grid">
            {connection.takes_key && (
              <TextField label={connection.key_set ? `API key (saved${connection.key_ending ? `, ends in ${connection.key_ending}` : ''}). Type a new one to replace it` : `API key${connection.needs_key ? '' : ' (only if the server needs one)'}`}
                type="password" autoComplete="off" value={key} onChange={setKey} placeholder={connection.key_set ? '••••••••' : 'Paste your key'} />
            )}
            {connection.address_editable && (
              <TextField label="Server address" value={address} onChange={setAddress} placeholder="http://localhost:1234/v1" />
            )}
            {models.length > 0 ? (
              <label className="gj-field">
                <span>Model</span>
                <select className="gj-input" value={model} onChange={(event) => setModel(event.target.value)}>
                  <option value="">Choose a model</option>
                  {!models.includes(model) && model && <option value={model}>{model}</option>}
                  {models.map((name) => <option key={name} value={name}>{name}</option>)}
                </select>
              </label>
            ) : (
              <TextField label={connection.is_command ? 'Model (optional; empty uses the tool’s own default)' : 'Model (press “Test connection” to pick from a list)'}
                value={model} onChange={setModel} />
            )}
          </div>
          {connection.key_page && connection.takes_key && <p className="gj-note"><a href={connection.key_page} target="_blank" rel="noreferrer">Where to get a key</a>. It is saved on this computer only.</p>}
          {connection.kind === 'ollama' && <p className="gj-note">Needs <a href={connection.key_page} target="_blank" rel="noreferrer">Ollama</a> installed and running, with at least one model downloaded.</p>}
          {tested && <p className={`gj-status ${tested.ok ? 'ok' : 'warn'}`} role="status"><span aria-hidden="true">{tested.ok ? '✓' : '!'}</span> {tested.message}</p>}
          <div className="gj-row">
            <button type="button" className="gj-btn ghost" disabled={working} onClick={() => assistant.test(connection.kind, values)}>
              {assistant.busy === connection.kind ? 'Working…' : 'Test connection'}
            </button>
            <button className="gj-btn ghost" disabled={working}>Save</button>
            <button type="button" className="gj-btn" disabled={working || connection.in_use} onClick={() => assistant.use(connection.kind, values)}>
              {connection.in_use ? 'In use' : 'Use this one'}
            </button>
          </div>
        </form>
      )}
    </Sheet>
  );
}
