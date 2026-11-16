import { request } from './http.js';

export function uploadResume(file) {
  const form = new FormData();
  form.append('file', file);
  return request('/resume/upload', { method: 'POST', form });
}
export const previewResume = (id) => request(`/resume/${id}`);
export const importResume = (draft) => request('/resume/import', { method: 'POST', body: draft });
export const readResumeWithAssistant = (id) => request(`/resume/${id}/assistant`, { method: 'POST' });
