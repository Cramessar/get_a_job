// Asks the AI assistant to suggest answers for the blank fields, and accepts the safe ones in one press.
export default function ProposalBar({ report, busy, assistant, onPropose, onAccept }) {
  const open = report.filter((row) => (row.status === 'blank' || row.status === 'check') && row.kind !== 'file' && row.kind !== 'checkbox');
  const suggested = open.filter((row) => row.proposal);
  const ready = suggested.filter((row) => !row.proposal.look_first);
  if (open.length === 0) return null;
  return (
    <div className="gj-proposal-bar">
      <div className="gj-row">
        <button className="gj-btn" disabled={busy} onClick={onPropose}>
          {suggested.length > 0 ? 'Ask the assistant again' : `Suggest answers for ${open.length} blank ${open.length === 1 ? 'field' : 'fields'} with AI`}
        </button>
        {ready.length > 0 && (
          <button className="gj-btn ghost" disabled={busy} onClick={() => onAccept(null)}>
            Accept {ready.length} {ready.length === 1 ? 'suggestion' : 'suggestions'} copied from your information
          </button>
        )}
      </div>
      <p className="gj-note">
        {suggested.length > 0
          ? `${suggested.length} suggested by ${assistant.label}. ${suggested.length - ready.length > 0 ? `${suggested.length - ready.length} need your eye first (written answers and questions only you can confirm), so accept those one at a time. ` : ''}Nothing is on the page until you accept it.`
          : 'The assistant reads the blank questions and your saved information, and suggests answers it can back up. You accept them; it fills nothing by itself.'}
      </p>
    </div>
  );
}
