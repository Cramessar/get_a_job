import { request } from './http.js';

export const readLetter = (applicationId) => request(`/letters/${applicationId}`);
export const savePosting = (applicationId, postingText, notes) => request(`/letters/${applicationId}/posting`, { method: 'PUT', body: { posting_text: postingText, letter_notes: notes } });
export const readPostingFromTab = (applicationId) => request(`/letters/${applicationId}/read-posting`, { method: 'POST' });
export const writeLetter = (applicationId) => request(`/letters/${applicationId}/write`, { method: 'POST' });
export const editLetter = (letterId, letter) => request(`/letters/letter/${letterId}`, { method: 'PUT', body: letter });
export const saveLetterAsWord = (letterId) => request(`/letters/letter/${letterId}/word`, { method: 'POST' });
export const letterWordAddress = (letterId) => `/api/letters/letter/${letterId}/word`;
