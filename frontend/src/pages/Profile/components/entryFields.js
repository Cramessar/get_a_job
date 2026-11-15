// Dates deliberately accept a year or month: imported resumes do not always give both.
const date = { placeholder: 'YYYY or YYYY-MM', pattern: '(19|20)[0-9]{2}(-(0[1-9]|1[0-2]))?', maxLength: 7 };
export const JOB_BOXES = [
  { key: 'company', label: 'Company' }, { key: 'title', label: 'Job title' }, { key: 'location', label: 'Location' },
  { key: 'start_date', label: 'Start date', ...date }, { key: 'end_date', label: 'End date', ...date },
  { key: 'is_current', label: 'I work here now', type: 'tick' },
  { key: 'description', label: 'Responsibilities and achievements', type: 'area' },
];
export const SCHOOL_BOXES = [
  { key: 'school', label: 'School' }, { key: 'degree', label: 'Degree' }, { key: 'field_of_study', label: 'Field of study' },
  { key: 'start_date', label: 'Start date', ...date }, { key: 'end_date', label: 'End or expected end date', ...date },
  { key: 'grade', label: 'Grade or GPA' },
];
