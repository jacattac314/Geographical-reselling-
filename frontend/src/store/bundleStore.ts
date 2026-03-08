import { create } from 'zustand';
import {
  Bundle,
  BundleSuggestion,
  getBundles,
  getBundleSuggestions,
  createBundle,
  deleteBundle,
  addItemToBundle,
  removeItemFromBundle,
} from '../api/bundles';

interface BundleStore {
  bundles: Bundle[];
  suggestions: BundleSuggestion[];
  currentBundle: Bundle | null;
  isLoading: boolean;
  error: string | null;
  fetchBundles: () => Promise<void>;
  fetchSuggestions: () => Promise<void>;
  createBundle: (title: string, description?: string) => Promise<Bundle>;
  deleteBundle: (id: number) => Promise<void>;
  setCurrentBundle: (bundle: Bundle | null) => void;
  addItem: (bundleId: number, listingId: number, role?: string) => Promise<void>;
  removeItem: (bundleId: number, listingId: number) => Promise<void>;
}

export const useBundleStore = create<BundleStore>((set, get) => ({
  bundles: [],
  suggestions: [],
  currentBundle: null,
  isLoading: false,
  error: null,

  fetchBundles: async () => {
    set({ isLoading: true });
    try {
      const bundles = await getBundles();
      set({ bundles });
    } catch (err: any) {
      set({ error: err.message });
    } finally {
      set({ isLoading: false });
    }
  },

  fetchSuggestions: async () => {
    try {
      const suggestions = await getBundleSuggestions();
      set({ suggestions });
    } catch {
      set({ suggestions: [] });
    }
  },

  createBundle: async (title, description) => {
    const bundle = await createBundle(title, description);
    set((state) => ({ bundles: [bundle, ...state.bundles] }));
    return bundle;
  },

  deleteBundle: async (id) => {
    await deleteBundle(id);
    set((state) => ({ bundles: state.bundles.filter((b) => b.id !== id) }));
  },

  setCurrentBundle: (bundle) => set({ currentBundle: bundle }),

  addItem: async (bundleId, listingId, role) => {
    await addItemToBundle(bundleId, listingId, role);
    await get().fetchBundles();
  },

  removeItem: async (bundleId, listingId) => {
    await removeItemFromBundle(bundleId, listingId);
    await get().fetchBundles();
  },
}));
