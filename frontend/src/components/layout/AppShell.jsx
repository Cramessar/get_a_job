import { NavLink, useLocation } from 'react-router';
import Brand from './Brand.jsx';
import Icon from './Icon.jsx';

const groups = [
  { label: 'Start here', paths: ['/getting-started'] },
  { label: 'Your next move', paths: ['/fill', '/applications', '/cover-letters'] },
  { label: 'Your essentials', paths: ['/profile', '/documents', '/answers', '/assistant'] },
];

export default function AppShell({ tabs, children }) {
  const { pathname } = useLocation();
  const current = tabs.find((tab) => tab.path === pathname);
  return (
    <div className="gj-shell">
      <a className="gj-skip" href="#main-content">Skip to content</a>
      <aside className="gj-side">
        <div className="gj-brand-block"><Brand /><p>A little less application.</p></div>
        <nav className="gj-nav" aria-label="Main navigation">
          {groups.map((group) => (
            <div className="gj-nav-group" key={group.label}>
              <p className="gj-eyebrow">{group.label}</p>
              {group.paths.map((path) => {
                const tab = tabs.find((item) => item.path === path);
                return <NavLink key={path} to={path}><Icon name={tab.icon} /><span>{tab.label}</span><span className="gj-nav-dot" aria-hidden="true" /></NavLink>;
              })}
            </div>
          ))}
        </nav>
        <div className="gj-side-note"><Icon name="shield" /><p><strong>You make the final move.</strong><span>Review every application.<br />Submit when you’re ready.</span></p></div>
      </aside>
      <div className="gj-workspace">
        <div className="gj-topbar"><span>Your workspace <span className="gj-breadcrumb-divider" aria-hidden="true">/</span> <strong>{current?.label || 'Apply'}</strong></span><span className="gj-local"><span aria-hidden="true" /> Saved on this computer</span></div>
        <main className="gj-main" id="main-content" tabIndex="-1">{children}</main>
        <footer className="gj-footer"><span>A little less application. A little more possibility.</span><span>Get a job.</span></footer>
      </div>
    </div>
  );
}
