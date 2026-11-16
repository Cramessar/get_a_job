// What the owner should know about an AI draft before using it: what it rests on, and what to check.
export default function DraftNotes({ draft }) {
  if (draft.problem) return <p className="gj-status warn" role="status"><span aria-hidden="true">!</span> {draft.problem}</p>;
  if (!draft.answer) {
    return <p className="gj-note" role="status">No draft: your saved information does not cover this. {draft.missing}</p>;
  }
  return (
    <div role="status">
      <p className="gj-note">A draft from the AI assistant. Read it, edit it, then press “Fill and save”.</p>
      {draft.based_on.length > 0
        ? <p className="gj-note">Based on: {draft.based_on.map((quote) => `“${quote}”`).join(' · ')}</p>
        : <p className="gj-status warn"><span aria-hidden="true">!</span> The assistant did not point to anything in your saved information. Check every claim.</p>}
      {draft.unbacked_figures.length > 0 && (
        <p className="gj-status warn"><span aria-hidden="true">!</span> These figures are not in your saved information: {draft.unbacked_figures.join(', ')}. Correct or remove them.</p>
      )}
      {draft.missing && <p className="gj-note">Not covered by your information: {draft.missing}</p>}
    </div>
  );
}
