// A consistent introduction on every workspace page.
export default function PageHeader({ title, children }) {
  return <header className="gj-page-header"><p className="gj-eyebrow">Make your next move</p><h1>{title}</h1><p className="gj-lede">{children}</p></header>;
}
