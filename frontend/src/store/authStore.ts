import { create } from 'zustand';
import { getMe, updateMe } from '../api/auth';

interface User {
  id: number;
  name: string;
  email: string;
  location_lat?: number;
  location_lng?: number;
  preferred_radius_km: number;
}

interface AuthStore {
  user: User | null;
  accessToken: string | null;
  isLoading: boolean;
  setTokens: (access: string, refresh: string) => void;
  loadUser: () => Promise<void>;
  updateLocation: (lat: number, lng: number, radius?: number) => Promise<void>;
  logout: () => void;
}

export const useAuthStore = create<AuthStore>((set, get) => ({
  user: null,
  accessToken: localStorage.getItem('access_token'),
  isLoading: false,

  setTokens: (access, refresh) => {
    localStorage.setItem('access_token', access);
    localStorage.setItem('refresh_token', refresh);
    set({ accessToken: access });
  },

  loadUser: async () => {
    set({ isLoading: true });
    try {
      const user = await getMe();
      set({ user });
    } catch {
      set({ user: null });
    } finally {
      set({ isLoading: false });
    }
  },

  updateLocation: async (lat, lng, radius) => {
    const data: any = { location_lat: lat, location_lng: lng };
    if (radius !== undefined) data.preferred_radius_km = radius;
    const user = await updateMe(data);
    set({ user });
  },

  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    set({ user: null, accessToken: null });
  },
}));
