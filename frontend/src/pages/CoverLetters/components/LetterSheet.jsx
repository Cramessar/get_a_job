import { useState } from 'react';
import { letterWordAddress } from '../../../api/letters.api.js';
import TextField from '../../../components/forms/TextField.jsx';
import Sheet from '../../../components/layout/Sheet.jsx';

// The letter itself, editable, with the buttons that turn it into the Word file for this application.
export default function LetterSheet({ saved, letters }) {
  const letter = saved.result.letter;
  const [salutation, setSalutation] = useState(letter.salutation);
  const [body, setBody] = useState(letter.paragraphs.join('\n\n'));
  const [closing, setClosing] = useState(letter.closing);
  const [signature, setSignature] = useState(letter.signature);
  const working = Boolean(letters.busy);
  const changed = salutation !== letter.salutation || body !== letter.paragraphs.join('\n\n') || closing !== letter.closing || signature !== letter.signature;
  const words = body.split(/\s+/).filter(Boolean).length;
  const save = () => letters.saveEdit(saved.id, { salutation, paragraphs: body.split(/\n\s*\n/), closing, signature });
  const contact = [letter.candidate.location, letter.candidate.phone, letter.candidate.email].filter(Boolean).join(' | ');

  return (
    <Sheet title="The letter" sub={`Dated ${letter.date}. The Word file adds your name and contact line above it: ${letter.candidate.name}${contact ? `, ${contact}` : ''}.`}>
      <div className="gj-stack" style={{ marginTop: 0 }}>
        <TextField label="Greeting" value={salutation} onChange={setSalutation} />
        <TextField label={`Body: ${words} words. Leave an empty line between paragraphs.`} type="area" rows={18} value={body} onChange={setBody} />
        <div className="gj-grid">
          <TextField label="Sign-off" value={closing} onChange={setClosing} />
          <TextField label="Signature" value={signature} onChange={setSignature} />
        </div>
        <div className="gj-row">
          <button className="gj-btn ghost" disabled={working || !changed} onClick={save}>Save my changes</button>
          <button className="gj-btn" disabled={working || changed} onClick={() => letters.saveWord(saved.id)}>
            {saved.document_id ? 'Make the Word file again' : 'Make the Word file and use it for this application'}
          </button>
          {saved.document_id && !changed && <a href={letterWordAddress(saved.id)}>Download the Word file</a>}
        </div>
        <p className="gj-note">
          {changed && 'Save your changes before making the Word file. '}
          {saved.document_id
            ? 'The Word file is saved and will be attached to cover letter boxes when you fill this application. Open it once to check it fits one page; the app cannot check that for you.'
            : 'Until you make the Word file, this application uses the general cover letter from Documents, if there is one.'}
        </p>
      </div>
    </Sheet>
  );
}
