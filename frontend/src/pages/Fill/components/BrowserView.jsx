import Sheet from '../../../components/layout/Sheet.jsx';
import BrowserUpload from './BrowserUpload.jsx';

// Only when the app runs in Docker: the browser it drives lives in the container, so show its screen here.
export default function BrowserView({ port, applicationId }) {
  const address = `${window.location.protocol}//${window.location.hostname}:${port}/vnc.html?autoconnect=1&resize=scale`;
  return (
    <Sheet title="The browser window" sub="This is the browser the app fills in. Click inside it to sign in, answer robot checks, move between pages and press Submit.">
      <BrowserUpload key={applicationId} applicationId={applicationId} />
      <iframe className="gj-screen" title="The app's browser window" src={address} />
      <p className="gj-note">
        Too small? <a href={address} target="_blank" rel="noreferrer">Open the browser window in its own tab</a>.
        To paste into it, use the clipboard button in the panel at its left edge.
      </p>
    </Sheet>
  );
}

