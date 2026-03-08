import React, { useEffect, useState } from 'react';
import Navbar from '../components/layout/Navbar';
import MapView from '../components/map/MapView';
import ListingCard from '../components/listings/ListingCard';
import ListingFilter from '../components/listings/ListingFilter';
import BundleSuggestionCard from '../components/bundles/BundleSuggestionCard';
import ContactSellerModal from '../components/messages/ContactSellerModal';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { useAuthStore } from '../store/authStore';
import { useListingStore } from '../store/listingStore';
import { useBundleStore } from '../store/bundleStore';
import { Listing } from '../api/listings';
import { triggerIngest } from '../api/listings';

const DEFAULT_CENTER: [number, number] = [37.7749, -122.4194]; // San Francisco

const DashboardPage: React.FC = () => {
  const { user, updateLocation } = useAuthStore();
  const { listings, filters, isLoading, fetchListings, setFilters } = useListingStore();
  const { suggestions, fetchSuggestions } = useBundleStore();
  const [contactListing, setContactListing] = useState<Listing | null>(null);
  const [activeTab, setActiveTab] = useState<'listings' | 'suggestions'>('listings');
  const [ingestStatus, setIngestStatus] = useState('');
  const [settingLocation, setSettingLocation] = useState(false);

  const center: [number, number] = user?.location_lat && user?.location_lng
    ? [user.location_lat, user.location_lng]
    : DEFAULT_CENTER;

  useEffect(() => {
    if (user?.location_lat && user?.location_lng) {
      setFilters({ lat: user.location_lat, lng: user.location_lng, radius_km: user.preferred_radius_km || 25 });
      fetchListings();
      fetchSuggestions();
    }
  }, [user]);

  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      alert('Geolocation not supported by your browser');
      return;
    }
    setSettingLocation(true);
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const { latitude: lat, longitude: lng } = pos.coords;
        await updateLocation(lat, lng, filters.radius_km || 25);
        setFilters({ lat, lng });
        fetchListings();
        fetchSuggestions();
        setSettingLocation(false);
      },
      () => {
        alert('Could not get your location');
        setSettingLocation(false);
      }
    );
  };

  const handleIngest = async (query: string) => {
    if (!user?.location_lat || !user?.location_lng) {
      alert('Set your location first!');
      return;
    }
    setIngestStatus('Fetching from eBay...');
    try {
      await triggerIngest(query, user.location_lat, user.location_lng, filters.radius_km || 25);
      setIngestStatus('Ingest started! Listings will appear shortly.');
      setTimeout(() => {
        fetchListings();
        fetchSuggestions();
        setIngestStatus('');
      }, 3000);
    } catch {
      setIngestStatus('Ingest failed. Check eBay API configuration.');
    }
  };

  const handleFiltersChange = (newFilters: any) => {
    setFilters(newFilters);
    fetchListings();
  };

  return (
    <div style={styles.page}>
      <Navbar />
      <div style={styles.body}>
        {/* Left sidebar */}
        <div style={styles.sidebar}>
          <ListingFilter
            filters={filters}
            onFiltersChange={handleFiltersChange}
            onIngest={handleIngest}
          />

          {!user?.location_lat && (
            <div style={styles.locationPrompt}>
              <p>Set your location to see nearby listings</p>
              <button
                onClick={handleUseMyLocation}
                disabled={settingLocation}
                style={styles.locationBtn}
              >
                {settingLocation ? 'Getting location...' : 'Use My Location'}
              </button>
            </div>
          )}

          {ingestStatus && <div style={styles.ingestStatus}>{ingestStatus}</div>}

          <div style={styles.tabs}>
            <button
              style={{ ...styles.tab, ...(activeTab === 'listings' ? styles.tabActive : {}) }}
              onClick={() => setActiveTab('listings')}
            >
              Listings ({listings.length})
            </button>
            <button
              style={{ ...styles.tab, ...(activeTab === 'suggestions' ? styles.tabActive : {}) }}
              onClick={() => setActiveTab('suggestions')}
            >
              AI Bundles ({suggestions.length})
            </button>
          </div>

          <div style={styles.listContainer}>
            {isLoading && <LoadingSpinner />}
            {activeTab === 'listings' && !isLoading && (
              listings.length === 0 ? (
                <p style={styles.emptyMsg}>No listings found. Try fetching from eBay or adjusting your location.</p>
              ) : (
                listings.map((l) => (
                  <ListingCard
                    key={l.id}
                    listing={l}
                    onContact={(l) => setContactListing(l)}
                  />
                ))
              )
            )}
            {activeTab === 'suggestions' && !isLoading && (
              suggestions.length === 0 ? (
                <p style={styles.emptyMsg}>No bundle suggestions yet. Fetch some listings first!</p>
              ) : (
                suggestions.map((s, i) => (
                  <BundleSuggestionCard key={i} suggestion={s} />
                ))
              )
            )}
          </div>
        </div>

        {/* Map */}
        <div style={styles.mapContainer}>
          <MapView
            listings={listings}
            center={center}
            radiusKm={filters.radius_km || 25}
            onListingClick={(l) => setContactListing(l)}
          />
        </div>
      </div>

      {contactListing && (
        <ContactSellerModal
          listing={contactListing}
          onClose={() => setContactListing(null)}
        />
      )}
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  page: { display: 'flex', flexDirection: 'column', height: '100vh' },
  body: { display: 'flex', flex: 1, overflow: 'hidden' },
  sidebar: {
    width: 360,
    minWidth: 320,
    display: 'flex',
    flexDirection: 'column',
    padding: '1rem',
    gap: '0.75rem',
    overflowY: 'auto',
    backgroundColor: '#f5f5f5',
    borderRight: '1px solid #e0e0e0',
  },
  mapContainer: { flex: 1 },
  locationPrompt: {
    background: '#fff3e0',
    borderRadius: 8,
    padding: '0.75rem',
    textAlign: 'center',
  },
  locationBtn: {
    padding: '0.4rem 1rem',
    background: '#ff9800',
    color: '#fff',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontWeight: 600,
  },
  ingestStatus: {
    background: '#e3f2fd',
    padding: '0.5rem 0.75rem',
    borderRadius: 4,
    fontSize: '0.85rem',
    color: '#1565c0',
  },
  tabs: { display: 'flex', gap: '0.5rem' },
  tab: {
    flex: 1, padding: '0.5rem',
    border: '1px solid #ccc', borderRadius: 4,
    background: '#fff', cursor: 'pointer', fontSize: '0.85rem',
  },
  tabActive: {
    background: '#1976d2', color: '#fff', border: '1px solid #1976d2',
  },
  listContainer: { flex: 1, overflowY: 'auto' },
  emptyMsg: { color: '#888', fontSize: '0.9rem', textAlign: 'center', padding: '1rem' },
};

export default DashboardPage;
