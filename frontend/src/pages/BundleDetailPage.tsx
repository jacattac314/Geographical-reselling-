import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import ListingCard from '../components/listings/ListingCard';
import ContactSellerModal from '../components/messages/ContactSellerModal';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { getBundle, Bundle, removeItemFromBundle } from '../api/bundles';
import { Listing } from '../api/listings';
import { useBundleStore } from '../store/bundleStore';

const BundleDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [bundle, setBundle] = useState<Bundle | null>(null);
  const [loading, setLoading] = useState(true);
  const [contactListing, setContactListing] = useState<Listing | null>(null);
  const { fetchBundles } = useBundleStore();

  useEffect(() => {
    if (id) {
      getBundle(Number(id))
        .then(setBundle)
        .finally(() => setLoading(false));
    }
  }, [id]);

  const handleRemoveItem = async (listingId: number) => {
    if (!bundle) return;
    if (!window.confirm('Remove this item from the bundle?')) return;
    await removeItemFromBundle(bundle.id, listingId);
    const updated = await getBundle(bundle.id);
    setBundle(updated);
    fetchBundles();
  };

  if (loading) return <><Navbar /><LoadingSpinner /></>;
  if (!bundle) return <><Navbar /><p style={{ padding: '2rem' }}>Bundle not found.</p></>;

  const listings = (bundle.items || [])
    .filter((item) => item.listing)
    .map((item) => item.listing as Listing);

  const totalPrice = listings.reduce((sum, l) => sum + (l.price ? Number(l.price) : 0), 0);

  return (
    <div style={styles.page}>
      <Navbar />
      <div style={styles.container}>
        <Link to="/bundles" style={styles.back}>← Back to Bundles</Link>

        <div style={styles.header}>
          <div>
            <h2 style={{ margin: '0 0 0.25rem' }}>{bundle.title}</h2>
            {bundle.description && <p style={styles.desc}>{bundle.description}</p>}
          </div>
          <div style={styles.statusBadge}>{bundle.status}</div>
        </div>

        <div style={styles.valueSummary}>
          <div style={styles.valueItem}>
            <span style={styles.valueLabel}>Items</span>
            <strong>{listings.length}</strong>
          </div>
          <div style={styles.valueItem}>
            <span style={styles.valueLabel}>Total Cost</span>
            <strong>${totalPrice.toFixed(2)}</strong>
          </div>
          <div style={styles.valueItem}>
            <span style={styles.valueLabel}>Bundle Value</span>
            <strong style={{ color: '#2e7d32' }}>
              ${bundle.estimated_value ? Number(bundle.estimated_value).toFixed(2) : '—'}
            </strong>
          </div>
          <div style={styles.valueItem}>
            <span style={styles.valueLabel}>Potential Profit</span>
            <strong style={{ color: '#1976d2' }}>
              {bundle.estimated_value
                ? `+$${(Number(bundle.estimated_value) - totalPrice).toFixed(2)}`
                : '—'}
            </strong>
          </div>
        </div>

        <h3>Bundle Items</h3>
        {listings.length === 0 ? (
          <p style={{ color: '#888' }}>No items in this bundle yet.</p>
        ) : (
          listings.map((listing) => (
            <div key={listing.id} style={styles.listingRow}>
              <ListingCard
                listing={listing}
                onContact={() => setContactListing(listing)}
              />
              <button
                onClick={() => handleRemoveItem(listing.id)}
                style={styles.removeBtn}
              >
                Remove
              </button>
            </div>
          ))
        )}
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
  page: { minHeight: '100vh', backgroundColor: '#f5f5f5' },
  container: { maxWidth: 900, margin: '0 auto', padding: '1.5rem' },
  back: { color: '#1976d2', textDecoration: 'none', fontSize: '0.9rem' },
  header: {
    display: 'flex', justifyContent: 'space-between',
    alignItems: 'flex-start', margin: '1rem 0',
  },
  desc: { color: '#555', margin: 0 },
  statusBadge: {
    padding: '0.25rem 0.75rem',
    background: '#1976d2', color: '#fff',
    borderRadius: 12, fontSize: '0.8rem', textTransform: 'capitalize',
  },
  valueSummary: {
    display: 'flex', gap: '1.5rem', flexWrap: 'wrap',
    background: '#fff', padding: '1rem 1.5rem',
    borderRadius: 8, boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
    marginBottom: '1.5rem',
  },
  valueItem: { display: 'flex', flexDirection: 'column', gap: 2 },
  valueLabel: { fontSize: '0.75rem', color: '#888', textTransform: 'uppercase' },
  listingRow: { position: 'relative', marginBottom: '0.5rem' },
  removeBtn: {
    position: 'absolute', top: '0.75rem', right: '0.75rem',
    padding: '0.2rem 0.6rem',
    background: '#fff', color: '#f44336',
    border: '1px solid #f44336', borderRadius: 4,
    cursor: 'pointer', fontSize: '0.8rem',
  },
};

export default BundleDetailPage;
