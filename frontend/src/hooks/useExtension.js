import { useEffect, useState } from 'react';

// Whether the Get a job browser extension is installed in this browser. The extension marks this page
// (extension/page/app_presence.js); it can do so a moment after the page starts, so look again briefly.
export function useExtension() {
  const read = () => document.documentElement.dataset.gajExtension || '';
  const [version, setVersion] = useState(read);
  useEffect(() => {
    if (version) return undefined;
    const watcher = new MutationObserver(() => setVersion(read()));
    watcher.observe(document.documentElement, { attributes: true, attributeFilter: ['data-gaj-extension'] });
    return () => watcher.disconnect();
  }, [version]);
  return { installed: Boolean(version), version };
}
