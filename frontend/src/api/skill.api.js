import { request } from './http.js';

export const readSkill = () => request('/skill');
export const removeSkill = () => request('/skill', { method: 'DELETE' });
export const copySkillContact = () => request('/skill/copy-contact', { method: 'POST' });
export function uploadSkill(file) {
  const form = new FormData();
  form.append('file', file);
  return request('/skill', { method: 'POST', form });
}
