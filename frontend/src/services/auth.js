/**
 * Auth service — login, register, logout, token management.
 */
import api from './api';

export async function login(phone, password) {
  const res = await api.post('/auth/login', { phone, password });
  const { access_token, user } = res.data;
  localStorage.setItem('sv-token', access_token);
  localStorage.setItem('sv-user', JSON.stringify(user));
  return user;
}

export async function register(data) {
  const res = await api.post('/auth/register', data);
  const { access_token, user } = res.data;
  localStorage.setItem('sv-token', access_token);
  localStorage.setItem('sv-user', JSON.stringify(user));
  return user;
}

export function logout() {
  localStorage.removeItem('sv-token');
  localStorage.removeItem('sv-user');
}

export function getStoredUser() {
  try {
    const raw = localStorage.getItem('sv-user');
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function isAuthenticated() {
  return !!localStorage.getItem('sv-token');
}

export async function fetchProfile() {
  const res = await api.get('/auth/me');
  return res.data;
}
