import axios from 'axios';

// Next.js same-origin API rewrite; never fall back to an unrelated live host.
const api = axios.create({ baseURL: '/api/v1', timeout: 15000 });
api.interceptors.request.use(config => {
  if (typeof window !== 'undefined') {
    const token = window.localStorage.getItem('auth_token');
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
export default api;
