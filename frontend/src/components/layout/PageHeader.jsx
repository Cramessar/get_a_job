// Title and one sentence on what the tab is for.
export default function PageHeader({ title, children }) {
  return (
    <header>
      <h1>{title}</h1>
      <p className="gj-lede">{children}</p>
    </header>
  );
}
