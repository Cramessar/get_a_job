import { request } from './http.js';

export const readStatus = () => request('/status');
