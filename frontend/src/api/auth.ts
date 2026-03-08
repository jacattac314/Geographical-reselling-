import client from './client';

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export async function register(name: string, email: string, password: string): Promise<TokenPair> {
  const resp = await client.post<TokenPair>('/auth/register', { name, email, password });
  return resp.data;
}

export async function login(email: string, password: string): Promise<TokenPair> {
  const resp = await client.post<TokenPair>('/auth/login', { email, password });
  return resp.data;
}

export async function getMe() {
  const resp = await client.get('/users/me');
  return resp.data;
}

export async function updateMe(data: {
  location_lat?: number;
  location_lng?: number;
  preferred_radius_km?: number;
  name?: string;
}) {
  const resp = await client.patch('/users/me', data);
  return resp.data;
}
