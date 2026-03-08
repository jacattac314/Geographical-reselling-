import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { register } from '../api/auth';
import { useAuthStore } from '../store/authStore';

const RegisterPage: React.FC = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { setTokens, loadUser } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const tokens = await register(name, email, password);
      setTokens(tokens.access_token, tokens.refresh_token);
      await loadUser();
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <h1 style={styles.title}>GeoResale</h1>
        <p style={styles.subtitle}>Create your account</p>
        <form onSubmit={handleSubmit}>
          <label style={styles.label}>Name</label>
          <input
            type="text" required
            value={name} onChange={(e) => setName(e.target.value)}
            style={styles.input} placeholder="Your name"
          />
          <label style={styles.label}>Email</label>
          <input
            type="email" required
            value={email} onChange={(e) => setEmail(e.target.value)}
            style={styles.input} placeholder="you@example.com"
          />
          <label style={styles.label}>Password</label>
          <input
            type="password" required minLength={6}
            value={password} onChange={(e) => setPassword(e.target.value)}
            style={styles.input} placeholder="Min 6 characters"
          />
          {error && <p style={styles.error}>{error}</p>}
          <button type="submit" disabled={loading} style={styles.btn}>
            {loading ? 'Creating account...' : 'Create Account'}
          </button>
        </form>
        <p style={styles.footer}>
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  page: {
    minHeight: '100vh', display: 'flex',
    alignItems: 'center', justifyContent: 'center',
    background: 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
  },
  card: {
    background: '#fff', borderRadius: 12,
    padding: '2rem', width: '100%', maxWidth: 400,
    boxShadow: '0 8px 32px rgba(0,0,0,0.2)',
  },
  title: { margin: '0 0 0.25rem', color: '#1976d2', textAlign: 'center' },
  subtitle: { color: '#666', textAlign: 'center', marginBottom: '1.5rem' },
  label: { display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: 4, marginTop: '0.75rem' },
  input: {
    width: '100%', padding: '0.6rem', border: '1px solid #ddd',
    borderRadius: 6, fontSize: '0.95rem',
  },
  btn: {
    width: '100%', marginTop: '1.25rem', padding: '0.75rem',
    background: '#1976d2', color: '#fff',
    border: 'none', borderRadius: 6, cursor: 'pointer',
    fontWeight: 700, fontSize: '1rem',
  },
  error: { color: '#f44336', fontSize: '0.85rem', margin: '0.5rem 0' },
  footer: { textAlign: 'center', marginTop: '1rem', color: '#666', fontSize: '0.9rem' },
};

export default RegisterPage;
