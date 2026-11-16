import { request } from './http.js';

export const readAssistant = () => request('/assistant');
export const saveConnection = (kind, values) => request(`/assistant/${kind}`, { method: 'PUT', body: values });
export const useConnection = (kind) => request(`/assistant/${kind}/use`, { method: 'POST' });
export const testConnection = (kind) => request(`/assistant/${kind}/test`, { method: 'POST' });
