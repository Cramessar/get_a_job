// Small local line icons. Decorative by default; controls provide the accessible name.
const paths = {
  arrow: 'M5 12h14m-5-5 5 5-5 5',
  apply: 'M7 3h7l4 4v5M14 3v5h5M7 3H5v18h8M8 12h4M8 16h2m5 1h6m-3-3 3 3-3 3',
  profile: 'M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM4 21v-2a8 8 0 0 1 16 0v2',
  answers: 'M4 4h16v12H9l-5 4V4Zm4 4h8m-8 4h5',
  documents: 'M7 3h7l5 5v13H7V3Zm7 0v6h5M3 7v14m8-8h4m-4 4h4',
  letter: 'M4 5h16v14H4V5Zm0 1 8 7 8-7',
  applications: 'M4 4h6v6H4V4Zm10 0h6v6h-6V4ZM4 14h6v6H4v-6Zm10 0h6v6h-6v-6Z',
  check: 'm5 12 4 4L19 6',
  spark: 'M12 3v4m0 10v4M3 12h4m10 0h4M6 6l2.5 2.5m7 7L18 18M18 6l-2.5 2.5m-7 7L6 18',
  shield: 'm12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6l8-3Zm-4 9 3 3 5-6',
  link: 'm10 14 4-4m-6 6-1 1a4 4 0 0 1-6-6l4-4a4 4 0 0 1 6 0m2 2 1-1a4 4 0 0 1 6 6l-4 4a4 4 0 0 1-6 0',
};
export default function Icon({ name, className = '' }) {
  return <svg className={`gj-icon ${className}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={paths[name] || paths.arrow} /></svg>;
}
