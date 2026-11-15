// The one place that talks to our server. Every *.api.js file goes through here.
export async function request(path, { method = 'GET', body, form } = {}) {
  const options = { method };
  if (form) options.body = form;
  if (body !== undefined) {
    options.body = JSON.stringify(body);
    options.headers = { 'Content-Type': 'application/json' };
  }
  let response;
  try {
    response = await fetch(`/api${path}`, options);
  } catch {
    throw new Error('The app is not answering. Check that the start window is still open.');
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = typeof data?.detail === 'string' ? data.detail : Array.isArray(data?.detail)
      ? data.detail.slice(0, 3).map((issue) => `${issue.loc?.slice(1).join(' › ') || 'Entry'}: ${issue.msg}`).join(' · ')
      : `The server answered with error ${response.status}.`;
    throw new Error(detail);
  }
  return data;
}

