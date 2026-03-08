import React from 'react';
import { Listing } from '../../api/listings';

interface Props {
  listing: Listing;
  onAddToBundle?: (listing: Listing) => void;
  onContact?: (listing: Listing) => void;
}

const ListingCard: React.FC<Props> = ({ listing, onAddToBundle, onContact }) => (
  <div style={styles.card}>
    {listing.images[0] && (
      <img
        src={listing.images[0]}
        alt={listing.title}
        style={styles.image}
      />
    )}
    <div style={styles.body}>
      <div style={styles.title}>{listing.title}</div>
      {listing.price && (
        <div style={styles.price}>${Number(listing.price).toFixed(2)}</div>
      )}
      <div style={styles.meta}>
        {listing.marketplace_source} &bull; {listing.status}
        {listing.extracted_tags?.condition && ` · ${listing.extracted_tags.condition}`}
      </div>
      <div style={styles.actions}>
        {onAddToBundle && (
          <button style={styles.btnPrimary} onClick={() => onAddToBundle(listing)}>
            + Bundle
          </button>
        )}
        {onContact && (
          <button style={styles.btnSecondary} onClick={() => onContact(listing)}>
            Contact
          </button>
        )}
        {listing.source_url && (
          <a href={listing.source_url} target="_blank" rel="noopener noreferrer" style={styles.link}>
            View
          </a>
        )}
      </div>
    </div>
  </div>
);

const styles: Record<string, React.CSSProperties> = {
  card: {
    display: 'flex',
    gap: '0.75rem',
    padding: '0.75rem',
    backgroundColor: '#fff',
    borderRadius: 8,
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
    marginBottom: '0.5rem',
  },
  image: {
    width: 80,
    height: 80,
    objectFit: 'cover',
    borderRadius: 4,
    flexShrink: 0,
  },
  body: { flex: 1, minWidth: 0 },
  title: {
    fontWeight: 600,
    fontSize: '0.9rem',
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    whiteSpace: 'nowrap',
    marginBottom: 4,
  },
  price: { color: '#2e7d32', fontWeight: 700, fontSize: '1rem', marginBottom: 2 },
  meta: { color: '#666', fontSize: '0.75rem', marginBottom: '0.5rem' },
  actions: { display: 'flex', gap: '0.5rem', flexWrap: 'wrap' },
  btnPrimary: {
    padding: '0.25rem 0.6rem',
    background: '#1976d2',
    color: '#fff',
    border: 'none',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: '0.8rem',
  },
  btnSecondary: {
    padding: '0.25rem 0.6rem',
    background: '#fff',
    color: '#1976d2',
    border: '1px solid #1976d2',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: '0.8rem',
  },
  link: { color: '#1976d2', fontSize: '0.8rem', alignSelf: 'center' },
};

export default ListingCard;
