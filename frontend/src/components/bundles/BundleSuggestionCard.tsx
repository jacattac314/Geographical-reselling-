import React from 'react';
import { BundleSuggestion } from '../../api/bundles';
import { useBundleStore } from '../../store/bundleStore';

interface Props {
  suggestion: BundleSuggestion;
}

const BundleSuggestionCard: React.FC<Props> = ({ suggestion }) => {
  const { createBundle, addItem } = useBundleStore();

  const handleSaveBundle = async () => {
    const title = `${suggestion.category_name} Bundle (${suggestion.listings.length} items)`;
    const bundle = await createBundle(title, `Auto-suggested bundle with ${suggestion.listings.length} compatible items.`);
    for (const listing of suggestion.listings) {
      try {
        await addItem(bundle.id, listing.id, 'complement');
      } catch {
        // ignore duplicate errors
      }
    }
    alert(`Bundle "${title}" saved!`);
  };

  return (
    <div style={styles.card}>
      <div style={styles.header}>
        <span style={styles.category}>{suggestion.category_name || 'Mixed'}</span>
        <span style={styles.score}>
          Match: {Math.round(suggestion.compatibility_score * 100)}%
        </span>
      </div>

      <div style={styles.listings}>
        {suggestion.listings.slice(0, 3).map((l) => (
          <div key={l.id} style={styles.listingRow}>
            {l.images[0] && (
              <img src={l.images[0]} alt={l.title} style={styles.thumb} />
            )}
            <span style={styles.listingTitle}>{l.title}</span>
            {l.price && (
              <span style={styles.listingPrice}>${Number(l.price).toFixed(0)}</span>
            )}
          </div>
        ))}
        {suggestion.listings.length > 3 && (
          <div style={{ color: '#888', fontSize: '0.8rem' }}>
            +{suggestion.listings.length - 3} more items
          </div>
        )}
      </div>

      <div style={styles.valuation}>
        <div>
          <span style={styles.label}>Individual total:</span>
          <span> ${suggestion.individual_total.toFixed(2)}</span>
        </div>
        <div>
          <span style={styles.label}>Bundle value:</span>
          <span style={{ color: '#2e7d32', fontWeight: 700 }}>
            {' '}${suggestion.estimated_bundle_value.toFixed(2)}
          </span>
        </div>
        <div style={styles.profit}>
          Potential profit: +${suggestion.profit_margin.toFixed(2)}
        </div>
      </div>

      <button onClick={handleSaveBundle} style={styles.saveBtn}>
        Save as Bundle
      </button>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  card: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: '1rem',
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
    marginBottom: '0.75rem',
    border: '1px solid #e3f2fd',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '0.75rem',
  },
  category: {
    fontWeight: 700,
    fontSize: '0.95rem',
    color: '#1976d2',
    textTransform: 'capitalize',
  },
  score: { fontSize: '0.8rem', color: '#666' },
  listings: { marginBottom: '0.75rem' },
  listingRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    marginBottom: '0.3rem',
    fontSize: '0.85rem',
  },
  thumb: { width: 36, height: 36, objectFit: 'cover', borderRadius: 4, flexShrink: 0 },
  listingTitle: { flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' },
  listingPrice: { color: '#555', flexShrink: 0, fontSize: '0.8rem' },
  valuation: { borderTop: '1px solid #f0f0f0', paddingTop: '0.5rem', marginBottom: '0.75rem', fontSize: '0.85rem' },
  label: { color: '#666' },
  profit: { color: '#2e7d32', fontWeight: 700, marginTop: '0.25rem' },
  saveBtn: {
    width: '100%',
    padding: '0.5rem',
    background: '#1976d2',
    color: '#fff',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontWeight: 600,
    fontSize: '0.9rem',
  },
};

export default BundleSuggestionCard;
