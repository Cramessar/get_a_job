// A short note. kind="warn" is for problems the reader should act on.
export default function Banner({ kind, children }) {
  if (!children) return null;
  return (
    <div className={`sx-banner${kind === 'warn' ? ' warn' : ''}`} role={kind === 'warn' ? 'alert' : 'status'}>
      <p>{kind === 'warn' ? <strong>Note: </strong> : null}{children}</p>
    </div>
  );
}
