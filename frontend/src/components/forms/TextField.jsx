// A labelled input. type="yesno" shows a Yes / No / not saved choice; "area" shows a tall box.
export default function TextField({ label, value, onChange, type = 'text', ...rest }) {
  const change = (event) => onChange(event.target.value);
  let input = <input className="gj-input" type={type} value={value ?? ''} onChange={change} {...rest} />;
  if (type === 'area') input = <textarea className="gj-input" value={value ?? ''} onChange={change} {...rest} />;
  if (type === 'yesno') {
    input = (
      <select className="gj-input" value={value ?? ''} onChange={change} {...rest}>
        <option value="">Not saved</option>
        <option value="Yes">Yes</option>
        <option value="No">No</option>
      </select>
    );
  }
  return (
    <label className="gj-field">
      <span>{label}</span>
      {input}
    </label>
  );
}
