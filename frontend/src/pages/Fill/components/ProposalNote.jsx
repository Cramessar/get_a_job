// One AI suggestion for a blank field: what it is, what it rests on, and the two things the owner can do with it.
export default function ProposalNote({ proposal, busy, onUse, onEdit }) {
  const kind = { fact: 'Copied from your information', choice: 'Chosen from this question’s options', written: 'Written from your information' }[proposal.kind];
  return (
    <div className="gj-proposal" role="status">
      <p className="gj-note"><strong>AI suggestion</strong> · {kind}</p>
      <div className="gj-value">{proposal.value}</div>
      {proposal.based_on.length > 0 && <p className="gj-note">Based on: {proposal.based_on.map((quote) => `“${quote}”`).join(' · ')}</p>}
      {proposal.unbacked_figures.length > 0 && (
        <p className="gj-status warn"><span aria-hidden="true">!</span> These figures are not in your saved information: {proposal.unbacked_figures.join(', ')}. Edit before using.</p>
      )}
      {proposal.look_first && proposal.unbacked_figures.length === 0 && <p className="gj-note">Read this one before using it; it is not part of “Accept”.</p>}
      <div className="gj-row">
        <button type="button" className="gj-btn ghost" disabled={busy} onClick={onUse}>Use it</button>
        <button type="button" className="gj-btn ghost" disabled={busy} onClick={onEdit}>Edit first</button>
      </div>
    </div>
  );
}
