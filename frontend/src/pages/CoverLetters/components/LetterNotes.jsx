import Sheet from '../../../components/layout/Sheet.jsx';

const EVIDENCE = { not_established: 'Not shown by your sources', partial: 'Partly shown', conflicting: 'Sources disagree' };
const KIND = { direct_evidence: 'Direct evidence', transferable_experience: 'Transferable experience', proposed_approach: 'Proposed approach' };

// What the writer wants you to know that does not belong in the letter: questions, fit notes, and its sources.
export default function LetterNotes({ result }) {
  const questions = result.clarification_questions || [];
  // A loosely written skill may return a note as plain text instead of the three named parts.
  const fit = (result.fit_notes || []).map((note) => (typeof note === 'string' ? { requirement: note, evidence_status: '', note: '' } : note));
  const evidence = result.evidence_notes || [];
  return (
    <>
      {questions.length > 0 && (
        <Sheet title="The writer needs answers first" sub="Answer these in the notes box above, then write the letter again.">
          <ul>{questions.map((question) => <li key={question}>{question}</li>)}</ul>
        </Sheet>
      )}
      {fit.length > 0 && (
        <Sheet title="Where does the posting ask for more than your sources show?" sub="For you only. None of this is in the letter.">
          <div className="gj-scroll">
            <table className="sx-table gj-stacked">
              <thead><tr><th>Requirement</th><th>Evidence</th><th>Note</th></tr></thead>
              <tbody>{fit.map((note) => <tr key={note.requirement}><td>{note.requirement}</td><td>{EVIDENCE[note.evidence_status] || note.evidence_status || '–'}</td><td>{note.note}</td></tr>)}</tbody>
            </table>
          </div>
        </Sheet>
      )}
      {evidence.length > 0 && (
        <Sheet title="What is each claim based on?" sub="Every claim in the letter with the source it came from. The app refuses a letter that cites a source you did not supply.">
          <div className="gj-scroll">
            <table className="sx-table gj-stacked">
              <thead><tr><th>Claim</th><th>Kind</th><th>Source</th></tr></thead>
              <tbody>{evidence.map((note) => <tr key={note.claim}><td>{note.claim}</td><td>{KIND[note.classification] || note.classification || '–'}</td><td>{note.source_ids.join(', ')}</td></tr>)}</tbody>
            </table>
          </div>
        </Sheet>
      )}
    </>
  );
}
