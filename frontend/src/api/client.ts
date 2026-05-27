const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000/api/v1';

export function getToken() {
  return localStorage.getItem('dataops_token');
}

export function setToken(token: string) {
  localStorage.setItem('dataops_token', token);
}

export function clearToken() {
  localStorage.removeItem('dataops_token');
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(options.headers);
  headers.set('Content-Type', 'application/json');
  if (token) headers.set('Authorization', `Bearer ${token}`);
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `HTTP ${response.status}`);
  }
  return response.json() as Promise<T>;
}
