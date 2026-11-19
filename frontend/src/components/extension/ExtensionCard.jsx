import { extensionDownloadAddress } from '../../api/extension.api.js';
import { useExtension } from '../../hooks/useExtension.js';
import Icon from '../layout/Icon.jsx';

// "Apply in your own browser": shows whether the extension is installed in this browser, and how to add it.
export default function ExtensionCard({ compact = false }) {
  const { installed, version } = useExtension();
  if (installed) {
    return (
      <section className="gj-extension-card is-ready" aria-labelledby="extension-title">
        <p className="gj-status ok"><Icon name="check" /> Extension added to this browser{version ? ` (version ${version})` : ''}</p>
        <h2 id="extension-title">Apply in your own browser</h2>
        <ol className="gj-plain-list">
          <li>Open a job application in this browser and sign in, with your usual password manager.</li>
          <li>Press <strong>Fill with Get a job</strong> on the page, or click the Get a job icon in the toolbar.</li>
          <li>Check what was filled, answer the rest (it is saved as you type), and submit when you are ready.</li>
        </ol>
        {!compact && <p className="gj-note">On known job sites the extension offers to fill as soon as the form appears, and on each next page of the form.</p>}
      </section>
    );
  }
  return (
    <section className="gj-extension-card" aria-labelledby="extension-title">
      <p className="gj-eyebrow">RECOMMENDED</p>
      <h2 id="extension-title">Apply in your own browser</h2>
      <p className="gj-lede">Add the Get a job extension to Chrome, Edge, Brave or Opera. It fills applications right where you
        already sign in, so your password manager and “Sign in with Google” keep working.</p>
      <ol className="gj-plain-list">
        <li><a className="gj-btn" href={extensionDownloadAddress} download>Download the extension <Icon name="arrow" /></a> and unzip it.</li>
        <li>Open <code>chrome://extensions</code> (Edge: <code>edge://extensions</code>) and turn on <strong>Developer mode</strong>.</li>
        <li>Press <strong>Load unpacked</strong> and choose the unzipped <strong>get-a-job-extension</strong> folder.</li>
        <li>Come back to this page. It will show “Extension added” once it sees it.</li>
      </ol>
      {!compact && <p className="gj-note">This is the developer-mode route until the extension is in the Chrome Web Store and Edge Add-ons.</p>}
    </section>
  );
}
