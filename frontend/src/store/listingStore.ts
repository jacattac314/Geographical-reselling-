import { create } from 'zustand';
import { getListings, Listing, ListingFilters } from '../api/listings';

interface ListingStore {
  listings: Listing[];
  filters: ListingFilters;
  isLoading: boolean;
  error: string | null;
  setFilters: (filters: Partial<ListingFilters>) => void;
  fetchListings: () => Promise<void>;
}

export const useListingStore = create<ListingStore>((set, get) => ({
  listings: [],
  filters: { radius_km: 25, page: 1, limit: 50 },
  isLoading: false,
  error: null,

  setFilters: (filters) => {
    set((state) => ({ filters: { ...state.filters, ...filters } }));
  },

  fetchListings: async () => {
    set({ isLoading: true, error: null });
    try {
      const listings = await getListings(get().filters);
      set({ listings });
    } catch (err: any) {
      set({ error: err.message || 'Failed to fetch listings' });
    } finally {
      set({ isLoading: false });
    }
  },
}));
