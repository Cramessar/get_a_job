import { useRef } from 'react';
import { Link } from 'react-router';
import Banner from '../../../components/feedback/Banner.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

// The writing skill: what is loaded, and the box to add or replace it.
export default function SkillSheet({ letters }) {
  const { skill, busy } = letters;
  const picker = useRef(null);
  const upload = (event) => {
    event.preventDefault();
    if (picker.current.files[0]) letters.uploadSkill(picker.current.files[0]);
  };
  return (
    <Sheet title={skill.loaded ? `Writing skill: ${skill.name}` : 'Add your writing skill'}
      sub={skill.loaded ? skill.description : 'A writing skill is a JSON file holding your writing rules and, if you choose, your career evidence. It stays on this computer.'}>
      {skill.loaded && skill.candidate_name && (
        <p className="gj-note">
          Holds career evidence for {skill.candidate_name}. It is used only when the name in Profile matches; anyone
          else is written about from their own Profile and résumé.
        </p>
      )}
      {!skill.key_set && (
        <Banner kind="warn">
          Writing needs an AI assistant. <Link to="/assistant">Set one up in the AI assistant tab</Link>, then come back here.
        </Banner>
      )}
      <form className="gj-row" onSubmit={upload} style={{ marginTop: 'var(--s3)' }}>
        <label className="gj-field">
          <span>{skill.loaded ? 'Replace with another skill file' : 'Skill file'}</span>
          <input className="gj-input" type="file" accept=".json,application/json" ref={picker} required />
        </label>
        <button className="gj-btn" disabled={Boolean(busy)}>{skill.loaded ? 'Replace skill' : 'Add skill'}</button>
        {skill.loaded && skill.has_contact && <button type="button" className="gj-btn ghost" disabled={Boolean(busy)} onClick={letters.copyContact}>Copy its contact details to Profile</button>}
        {skill.loaded && <button type="button" className="gj-btn ghost" disabled={Boolean(busy)} onClick={letters.removeSkill}>Remove skill</button>}
      </form>
    </Sheet>
  );
}
