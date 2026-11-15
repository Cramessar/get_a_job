import { Link } from 'react-router';
import Icon from '../../../components/layout/Icon.jsx';

export function Welcome() {
  return (
    <header className="gj-welcome">
      <div>
        <p className="gj-eyebrow"><span className="sx-sun" aria-hidden="true" /> Your next chapter starts here</p>
        <h1>Big possibilities.<br /><em>Less paperwork.</em></h1>
        <p className="gj-lede">Bring your experience. We’ll help with the repeat typing.<br className="gj-desktop-break" /> One application at a time, always in your hands.</p>
      </div>
      <div className="gj-paper-art" aria-hidden="true">
        <div className="gj-art-orbit" />
        <div className="gj-art-paper gj-art-back" />
        <div className="gj-art-paper gj-art-front"><span className="gj-art-seal"><Icon name="profile" /></span><span className="gj-art-line" /><span className="gj-art-line short" /><span className="gj-art-check"><Icon name="check" /></span><span className="gj-art-rule" /><span className="gj-art-rule" /><span className="gj-art-rule short" /></div>
        <span className="gj-art-arrow"><Icon name="arrow" /></span>
        <span className="gj-art-caption">ON TO YOUR NEXT CHAPTER</span>
      </div>
    </header>
  );
}

const essentials = [
  { to: '/profile', icon: 'profile', title: 'Make it yours', text: 'Add the facts you’re asked for again and again.', action: 'Build your profile' },
  { to: '/documents', icon: 'documents', title: 'Bring your experience', text: 'Save a résumé to attach to your applications.', action: 'Add your résumé' },
  { to: '/answers', icon: 'answers', title: 'Answer once', text: 'Keep your answers ready for the next time.', action: 'Save an answer' },
];
export function Essentials() {
  return (
    <section className="gj-essentials" aria-labelledby="essentials-title">
      <div className="gj-section-heading"><h2 id="essentials-title">A little prep goes a long way.</h2><span>YOUR APPLICATION ESSENTIALS</span></div>
      <div className="gj-essential-grid">{essentials.map((item, index) => (
        <Link className="gj-essential" to={item.to} key={item.to}>
          <div className="gj-essential-top"><Icon name={item.icon} /><span>0{index + 1}</span></div>
          <h3>{item.title}</h3><p>{item.text}</p><span className="gj-essential-action">{item.action}<Icon name="arrow" /></span>
        </Link>
      ))}</div>
    </section>
  );
}
