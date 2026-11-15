import { Link } from 'react-router';

// The rising arrow is shared with the favicon. Keep the wordmark as readable text.
export default function Brand() {
  return (
    <Link className="gj-brand" to="/getting-started" aria-label="Get a job — home">
      <svg className="gj-brand-mark" viewBox="0 0 40 40" fill="none" aria-hidden="true">
        <rect width="40" height="40" rx="12" fill="currentColor" />
        <path className="gj-brand-arrow" d="M12 27 27 12M13 12h14v14" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <span>get a job<span className="gj-brand-dot">.</span></span>
    </Link>
  );
}
