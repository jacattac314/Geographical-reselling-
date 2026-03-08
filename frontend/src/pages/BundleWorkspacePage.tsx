import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import BundleCard from '../components/bundles/BundleCard';
import LoadingSpinner from '../components/common/LoadingSpinner';
import { useBundleStore } from '../store/bundleStore';

const BundleWorkspacePage: React.FC = () => {
  const { bundles, isLoading, fetchBundles, createBundle, deleteBundle } = useBundleStore();
  const [showCreate, setShowCreate] = useState(false);
  const [newTitle, setNewTitle] = useState('');
  const [newDesc, setNewDesc] = useState('');
  const [creating, setCreating] = useState(false);

  useEffect(() => {
    fetchBundles();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    setCreating(true);
    try {
      await createBundle(newTitle, newDesc);
      setNewTitle('');
      setNewDesc('');
      setShowCreate(false);
    } finally {
      setCreating(false);
    }
  };

  return (
    <div style={styles.page}>
      <Navbar />
      <div style={styles.container}>
        <div style={styles.header}>
          <h2 style={{ margin: 0 }}>My Bundles</h2>
          <button onClick={() => setShowCreate(!showCreate)} style={styles.createBtn}>
            {showCreate ? 'Cancel' : '+ New Bundle'}
          </button>
        </div>

        {showCreate && (
          <form onSubmit={handleCreate} style={styles.createForm}>
            <input
              type="text" required
              placeholder="Bundle title (e.g. Oak Dining Set)"
              value={newTitle}
              onChange={(e) => setNewTitle(e.target.value)}
              style={styles.input}
            />
            <textarea
              placeholder="Description (optional)"
              value={newDesc}
              onChange={(e) => setNewDesc(e.target.value)}
              rows={3}
              style={styles.textarea}
            />
            <button type="submit" disabled={creating} style={styles.submitBtn}>
              {creating ? 'Creating...' : 'Create Bundle'}
            </button>
          </form>
        )}

        {isLoading ? (
          <LoadingSpinner />
        ) : bundles.length === 0 ? (
          <div style={styles.empty}>
            <p>No bundles yet.</p>
            <p>
              Go to the <Link to="/dashboard">Dashboard</Link> to find listings and save AI-suggested bundles.
            </p>
          </div>
        ) : (
          <div style={styles.grid}>
            {bundles.map((b) => (
              <BundleCard
                key={b.id}
                bundle={b}
                onDelete={(id) => {
                  if (window.confirm('Archive this bundle?')) deleteBundle(id);
                }}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  page: { minHeight: '100vh', backgroundColor: '#f5f5f5' },
  container: { maxWidth: 900, margin: '0 auto', padding: '1.5rem' },
  header: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    marginBottom: '1.5rem',
  },
  createBtn: {
    padding: '0.5rem 1rem', background: '#1976d2', color: '#fff',
    border: 'none', borderRadius: 6, cursor: 'pointer', fontWeight: 600,
  },
  createForm: {
    background: '#fff', borderRadius: 8, padding: '1.25rem',
    marginBottom: '1.5rem', boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
  },
  input: {
    width: '100%', padding: '0.6rem', border: '1px solid #ddd',
    borderRadius: 4, fontSize: '0.95rem', marginBottom: '0.75rem',
  },
  textarea: {
    width: '100%', padding: '0.6rem', border: '1px solid #ddd',
    borderRadius: 4, fontSize: '0.9rem', marginBottom: '0.75rem', resize: 'vertical',
  },
  submitBtn: {
    padding: '0.5rem 1.5rem', background: '#4caf50', color: '#fff',
    border: 'none', borderRadius: 4, cursor: 'pointer', fontWeight: 600,
  },
  empty: { textAlign: 'center', color: '#666', padding: '3rem 0' },
  grid: { display: 'grid', gap: '0.75rem' },
};

export default BundleWorkspacePage;
