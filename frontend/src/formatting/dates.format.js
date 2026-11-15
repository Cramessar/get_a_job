// "2026-11-15T10:00:00+00:00" -> "Nov 15, 2026". An empty or unreadable date shows as a dash.
export function friendlyDate(text) {
  const date = text ? new Date(text) : null;
  if (!date || Number.isNaN(date.getTime())) return '–';
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}
