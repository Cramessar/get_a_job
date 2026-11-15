import { request } from './http.js';

export const readProfile = () => request('/profile');
export const saveFacts = (facts) => request('/profile/facts', { method: 'PUT', body: facts });
export const addEntry = (list, values) => request(`/profile/${list}`, { method: 'POST', body: values });
export const changeEntry = (list, id, values) => request(`/profile/${list}/${id}`, { method: 'PUT', body: values });
export const removeEntry = (list, id) => request(`/profile/${list}/${id}`, { method: 'DELETE' });
