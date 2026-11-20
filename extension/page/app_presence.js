// Runs on pages served from this computer. Marks the Get a job app's own page so it can tell
// the extension is installed in this browser. It reads nothing and sends nothing.
document.documentElement.dataset.gajExtension = chrome.runtime.getManifest().version;
