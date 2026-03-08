import React, { useState } from 'react';
import { ListingFilters } from '../../api/listings';

interface Props {
  filters: ListingFilters;
  onFiltersChange: (filters: Partial<ListingFilters>) => void;
  onIngest?: (query: string) => void;
}

const ListingFilter: React.FC<Props> = ({ filters, onFiltersChange, onIngest }) => {
  const [ingestQuery, setIngestQuery] = useState('furniture');

  return (
    <div style={styles.container}>
      <div style={styles.section}>
        <label style={styles.label}>Radius: {filters.radius_km || 25} km</label>
        <input
          type="range"
          min={1}
          max={100}
          value={filters.radius_km || 25}
          onChange={(e) => onFiltersChange({ radius_km: Number(e.target.value) })}
          style={{ width: '100%' }}
        />
      </div>

      <div style={styles.section}>
        <label style={styles.label}>Min Price ($)</label>
        <input
          type="number"
          placeholder="0"
          value={filters.min_price || ''}
          onChange={(e) => onFiltersChange({ min_price: e.target.value ? Number(e.target.value) : undefined })}
          style={styles.input}
        />
      </div>

      <div style={styles.section}>
        <label style={styles.label}>Max Price ($)</label>
        <input
          type="number"
          placeholder="Any"
          value={filters.max_price || ''}
          onChange={(e) => onFiltersChange({ max_price: e.target.value ? Number(e.target.value) : undefined })}
          style={styles.input}
        />
      </div>

      {onIngest && (
        <div style={styles.section}>
          <label style={styles.label}>Search eBay</label>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <input
              type="text"
              value={ingestQuery}
              onChange={(e) => setIngestQuery(e.target.value)}
              style={{ ...styles.input, flex: 1 }}
              placeholder="furniture, electronics..."
            />
            <button
              onClick={() => onIngest(ingestQuery)}
              style={styles.ingestBtn}
            >
              Fetch
            </button>
          </div>
          <small style={{ color: '#666', fontSize: '0.75rem' }}>
            Pulls listings from eBay API
          </small>
        </div>
      )}
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  container: {
    padding: '1rem',
    backgroundColor: '#fff',
    borderRadius: 8,
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
  },
  section: { marginBottom: '1rem' },
  label: { display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: 4 },
  input: {
    width: '100%',
    padding: '0.4rem 0.6rem',
    border: '1px solid #ccc',
    borderRadius: 4,
    fontSize: '0.9rem',
  },
  ingestBtn: {
    padding: '0.4rem 0.8rem',
    background: '#4caf50',
    color: '#fff',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    flexShrink: 0,
  },
};

export default ListingFilter;
