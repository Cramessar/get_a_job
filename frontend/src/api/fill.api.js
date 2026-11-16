import { request } from './http.js';

export const readOpenSessions = () => request('/fill/open');
export const openApplication = (url) => request('/fill/open', { method: 'POST', body: { url } });
export const reopenApplication = (id) => request(`/fill/${id}/reopen`, { method: 'POST' });
export const fillPage = (id) => request(`/fill/${id}/fill`, { method: 'POST' });
export const learnFromPage = (id) => request(`/fill/${id}/learn`, { method: 'POST' });
export const answerField = (id, fieldId, answer) => request(`/fill/${id}/answer`, { method: 'POST', body: { field_id: fieldId, answer, save: true } });

export const readLearning = (id) => request(`/fill/${id}/learning`);
export const changeLearning = (id, enabled) => request(`/fill/${id}/learning`, { method: 'PUT', body: { enabled } });
export const draftAnswer = (id, fieldId) => request(`/fill/${id}/draft`, { method: 'POST', body: { field_id: fieldId } });
export const proposeAnswers = (id) => request(`/fill/${id}/propose`, { method: 'POST' });
export const acceptProposals = (id, fieldIds) => request(`/fill/${id}/accept`, { method: 'POST', body: { field_ids: fieldIds } });
