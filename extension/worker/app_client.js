// Talks to the Get a job app running on this computer. Nothing here talks to any other server.
// The app runs on the first free one of these ports (see desktop/launcher/desktop_server.py), so the extension
// finds it without being told. A port saved in the panel's Settings is the only one tried.
const APP_PORTS = [8765, 8766, 8767, 8768, 8769];
const NOT_RUNNING = 'Get a job is not running. Open the Get a job app, then try again.';

export async function appAddress() {
  const { port } = await chrome.storage.local.get('port');
  const { foundPort } = await chrome.storage.session.get('foundPort');
  return `http://127.0.0.1:${port || foundPort || APP_PORTS[0]}`;
}

async function findApp() {
  const { port } = await chrome.storage.local.get('port');
  for (const candidate of port ? [port] : APP_PORTS) {
    try {
      const response = await fetch(`http://127.0.0.1:${candidate}/api/extension/hello`, { signal: AbortSignal.timeout(1500) });
      const answer = response.ok ? await response.json() : null;
      if (answer && answer.app === 'get-a-job') {
        await chrome.storage.session.set({ foundPort: candidate });
        return answer;
      }
    } catch {
      // Nothing there, or another program: try the next port.
    }
  }
  return null;
}

async function call(path, options = {}) {
  let response;
  try {
    response = await fetch(`${await appAddress()}${path}`, { ...options, signal: AbortSignal.timeout(options.wait || 120000) });
  } catch {
    throw new Error(NOT_RUNNING);
  }
  if (!response.ok) {
    const problem = await response.json().catch(() => null);
    throw new Error(problem && typeof problem.detail === 'string' ? problem.detail : `The app answered with error ${response.status}.`);
  }
  return response;
}

export async function hello() {
  const answer = await findApp();
  if (!answer) throw new Error(NOT_RUNNING);
  return answer;
}

export async function post(path, body) {
  return (await call(path, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) })).json();
}

// A saved document, ready to hand to a page's upload box.
export async function documentFile(documentId, filename) {
  const response = await call(`/api/extension/documents/${documentId}`);
  const bytes = new Uint8Array(await response.arrayBuffer());
  let text = '';
  for (let i = 0; i < bytes.length; i += 0x8000) text += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return { filename, type: response.headers.get('content-type') || '', base64: btoa(text) };
}

export async function appStatus() {
  try {
    const answer = await hello();
    return { running: true, address: await appAddress(), assistant: answer.assistant };
  } catch (error) {
    return { running: false, address: await appAddress(), problem: error.message };
  }
}
