import { request } from './http.js';

export const readUploadRequest = (id) => request(`/fill/${id}/upload`);
export const attachSavedFile = (id, requestId, documentId) => request(`/fill/${id}/upload/saved`, {
  method: 'POST', body: { request_id: requestId, document_id: Number(documentId) },
});
export const cancelUpload = (id, requestId) => request(`/fill/${id}/upload/cancel`, {
  method: 'POST', body: { request_id: requestId },
});
export function attachComputerFile(id, requestId, file) {
  const form = new FormData();
  form.append('request_id', requestId);
  form.append('file', file);
  return request(`/fill/${id}/upload/file`, { method: 'POST', form });
}
