import { request } from './http.js';

export const readApplications = () => request('/applications');
export const changeApplication = (id, changes) => request(`/applications/${id}`, { method: 'PATCH', body: changes });
export const removeApplication = (id) => request(`/applications/${id}`, { method: 'DELETE' });
