import { useState } from 'react';
import TextField from '../../../components/forms/TextField.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

// Step one: the address of the application to open.
export default function OpenForm({ busy, onOpen, inContainer }) {
  const [url, setUrl] = useState('');
  const submit = (event) => { event.preventDefault(); onOpen(url); };
  return (
    <Sheet title="Which application?" sub={inContainer ? "The page opens in the app's browser window, shown on this tab once it loads." : "The page opens in the app's browser window, which may appear behind this one."}>
      <form className="gj-row" onSubmit={submit}>
        <TextField label="Application address" type="url" placeholder="https://" value={url} onChange={setUrl} required />
        <button className="gj-btn" disabled={Boolean(busy)}>{busy || 'Open application'}</button>
      </form>
    </Sheet>
  );
}
