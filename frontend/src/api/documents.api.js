import { request } from './http.js';

export const readDocuments = () => request('/documents');
export const removeDocument = (id) => request(`/documents/${id}`, { method: 'DELETE' });
export const makeDefaultDocument = (id) => request(`/documents/${id}/default`, { method: 'POST' });
export function addDocument(kind, file) {
  const form = new FormData();
  form.append('kind', kind);
  form.append('file', file);
  return request('/documents', { method: 'POST', form });
}
