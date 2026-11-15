import { request } from './http.js';

export const readAnswers = () => request('/answers');
export const saveAnswer = (question, answer) => request('/answers', { method: 'POST', body: { question, answer } });
export const removeAnswer = (id) => request(`/answers/${id}`, { method: 'DELETE' });

export const updateAnswer = (id, question, answer) => request(`/answers/${id}`, { method: 'PUT', body: { question, answer } });
