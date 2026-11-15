import TextField from '../../../components/forms/TextField.jsx';

export default function EntryFields({ boxes, values, onChange }) {
  const set = (key) => (value) => onChange({ ...values, [key]: value,
    ...(key === 'is_current' && value ? { end_date: '' } : {}) });
  return <>
    <div className="gj-grid">{boxes.filter((box) => !['tick', 'area'].includes(box.type)).map(({ key, label, type, ...rest }) => (
      <TextField key={key} label={label} type={type || 'text'} value={values[key]} onChange={set(key)} {...rest}
        disabled={key === 'end_date' && Boolean(values.is_current)} />
    ))}</div>
    {boxes.filter((box) => box.type === 'tick').map((box) => (
      <label key={box.key} className="gj-entry-current"><input type="checkbox" checked={Boolean(values[box.key])}
        onChange={(event) => set(box.key)(event.target.checked)} />{box.label}</label>
    ))}
    {boxes.filter((box) => box.type === 'area').map((box) => (
      <TextField key={box.key} label={box.label} type="area" value={values[box.key]} onChange={set(box.key)} />
    ))}
  </>;
}
