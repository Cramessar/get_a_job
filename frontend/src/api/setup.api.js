import { request } from './http.js';

export const readSetup = () => request('/setup');
export const saveSetup = (state) => request('/setup', { method: 'PUT', body: state });
