import { CourtCase, UserRole } from '../types';

const API_URL = (import.meta.env.VITE_API_URL || 'http://localhost:8000/api').replace(/\/$/, '');
const TOKEN_KEY = 'nyayaflow_access_token';

export interface SessionUser { display_name: string; role: UserRole; id_number: string }

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = sessionStorage.getItem(TOKEN_KEY);
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`);
  return body as T;
}

export async function login(role: UserRole, idNumber: string, mobile: string): Promise<SessionUser> {
  const result = await request<{ token: string; user: SessionUser }>('/auth/login', {
    method: 'POST', body: JSON.stringify({ role, id_number: idNumber, mobile }),
  });
  sessionStorage.setItem(TOKEN_KEY, result.token);
  return result.user;
}

export const logout = () => sessionStorage.removeItem(TOKEN_KEY);
export const hasSession = () => Boolean(sessionStorage.getItem(TOKEN_KEY));
export const getMe = () => request<SessionUser>('/me');
export const listCases = () => request<CourtCase[]>('/cases');
export const createCase = (courtCase: CourtCase) => request<CourtCase>('/cases', {
  method: 'POST', body: JSON.stringify(courtCase),
});
export const updateCase = (id: string, status: string) => request<CourtCase>(`/cases/${encodeURIComponent(id)}`, {
  method: 'PATCH', body: JSON.stringify({ status }),
});
export const resetCases = () => request<{ status: string; count: number }>('/cases/reset', { method: 'POST' });
export const analyzeCase = (courtCase: Partial<CourtCase>) => request<Record<string, unknown>>('/ai/analyze', {
  method: 'POST', body: JSON.stringify(courtCase),
});
export const generateAgreement = (courtCase: CourtCase, notes: string) => request<{ text: string; source: string }>('/ai/agreement', {
  method: 'POST', body: JSON.stringify({ case: courtCase, notes }),
});
