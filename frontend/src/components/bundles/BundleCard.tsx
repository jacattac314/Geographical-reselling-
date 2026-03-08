import React from 'react';
import { Link } from 'react-router-dom';
import { Bundle } from '../../api/bundles';

interface Props {
  bundle: Bundle;
  onDelete?: (id: number) => void;
}

const BundleCard: React.FC<Props> = ({ bundle, onDelete }) => (
  <div style={styles.card}>
    <div style={styles.header}>
      <Link to={`/bundles/${bundle.id}`} style={styles.title}>
        {bundle.title}
      </Link>
      <span style={{ ...styles.badge, background: statusColors[bundle.status] || '#999' }}>
        {bundle.status}
      </span>
    </div>
    {bundle.description && <p style={styles.desc}>{bundle.description}</p>}
    {bundle.estimated_value && (
      <p style={styles.value}>
        Estimated value: <strong>${Number(bundle.estimated_value).toFixed(2)}</strong>
      </p>
    )}
    <div style={styles.footer}>
      <span style={styles.meta}>
        {bundle.items?.length || 0} items &bull; {new Date(bundle.created_at).toLocaleDateString()}
      </span>
      {onDelete && (
        <button onClick={() => onDelete(bundle.id)} style={styles.deleteBtn}>
          Archive
        </button>
      )}
    </div>
  </div>
);

const statusColors: Record<string, string> = {
  draft: '#ff9800',
  active: '#2196f3',
  sold: '#4caf50',
  archived: '#9e9e9e',
};

const styles: Record<string, React.CSSProperties> = {
  card: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: '1rem',
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
    marginBottom: '0.75rem',
  },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 },
  title: { fontWeight: 700, fontSize: '1rem', color: '#1976d2', textDecoration: 'none' },
  badge: {
    padding: '0.15rem 0.5rem',
    borderRadius: 12,
    color: '#fff',
    fontSize: '0.75rem',
    textTransform: 'capitalize',
  },
  desc: { color: '#555', fontSize: '0.85rem', margin: '0.25rem 0' },
  value: { color: '#2e7d32', fontSize: '0.9rem', margin: '0.25rem 0' },
  footer: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '0.5rem' },
  meta: { color: '#888', fontSize: '0.8rem' },
  deleteBtn: {
    padding: '0.2rem 0.6rem',
    background: '#fff',
    color: '#f44336',
    border: '1px solid #f44336',
    borderRadius: 4,
    cursor: 'pointer',
    fontSize: '0.8rem',
  },
};

export default BundleCard;
