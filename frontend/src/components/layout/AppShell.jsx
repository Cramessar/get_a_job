import { NavLink } from 'react-router';

// The frame around every tab: app name, tab list, and the page itself.
export default function AppShell({ tabs, children }) {
  return (
    <div className="gj-shell">
      <aside className="gj-side">
        <p className="gj-brand">Get a job</p>
        <nav className="gj-nav" aria-label="Tabs">
          {tabs.map((tab) => (
            <NavLink key={tab.path} to={tab.path}>
              <span className="sx-sun" aria-hidden="true" />
              {tab.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="gj-main">{children}</main>
    </div>
  );
}
