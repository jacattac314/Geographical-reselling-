import React, { useState } from 'react';
import { Listing } from '../../api/listings';
import { sendMessage } from '../../api/messages';

interface Props {
  listing: Listing;
  onClose: () => void;
}

const ContactSellerModal: React.FC<Props> = ({ listing, onClose }) => {
  const [phone, setPhone] = useState('');
  const [message, setMessage] = useState(
    `Hi! I'm interested in your listing: "${listing.title}" (${listing.price ? `$${listing.price}` : 'price TBD'}). Is it still available? Can we arrange a pickup?`
  );
  const [sending, setSending] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  const handleSend = async () => {
    setSending(true);
    setError('');
    try {
      await sendMessage(listing.id, message, phone || undefined);
      setSent(true);
    } catch (e: any) {
      setError(e.response?.data?.detail || 'Failed to send message');
    } finally {
      setSending(false);
    }
  };

  return (
    <div style={styles.overlay} onClick={onClose}>
      <div style={styles.modal} onClick={(e) => e.stopPropagation()}>
        <div style={styles.header}>
          <h3 style={{ margin: 0 }}>Contact Seller</h3>
          <button onClick={onClose} style={styles.closeBtn}>✕</button>
        </div>

        <p style={styles.listingTitle}>{listing.title}</p>

        {sent ? (
          <div style={styles.success}>
            Message logged successfully!
            {phone && ' SMS sent via Twilio.'}
          </div>
        ) : (
          <>
            <label style={styles.label}>Phone number (optional, for SMS)</label>
            <input
              type="tel"
              placeholder="+1 555 000 0000"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              style={styles.input}
            />

            <label style={styles.label}>Message</label>
            <textarea
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              rows={5}
              style={styles.textarea}
            />

            {error && <p style={styles.error}>{error}</p>}

            <button
              onClick={handleSend}
              disabled={sending || !message.trim()}
              style={styles.sendBtn}
            >
              {sending ? 'Sending...' : 'Send Message'}
            </button>
          </>
        )}
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  overlay: {
    position: 'fixed', inset: 0,
    background: 'rgba(0,0,0,0.5)',
    display: 'flex', alignItems: 'center', justifyContent: 'center',
    zIndex: 1000,
  },
  modal: {
    background: '#fff',
    borderRadius: 8,
    padding: '1.5rem',
    width: '100%',
    maxWidth: 480,
    boxShadow: '0 4px 20px rgba(0,0,0,0.3)',
  },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' },
  closeBtn: { background: 'none', border: 'none', cursor: 'pointer', fontSize: '1.1rem', color: '#666' },
  listingTitle: { color: '#333', fontSize: '0.9rem', marginBottom: '1rem', fontStyle: 'italic' },
  label: { display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: 4 },
  input: {
    width: '100%', padding: '0.5rem', border: '1px solid #ccc',
    borderRadius: 4, fontSize: '0.9rem', marginBottom: '1rem',
  },
  textarea: {
    width: '100%', padding: '0.5rem', border: '1px solid #ccc',
    borderRadius: 4, fontSize: '0.9rem', marginBottom: '1rem', resize: 'vertical',
  },
  sendBtn: {
    width: '100%', padding: '0.6rem',
    background: '#1976d2', color: '#fff',
    border: 'none', borderRadius: 4, cursor: 'pointer',
    fontWeight: 600, fontSize: '1rem',
  },
  error: { color: '#f44336', fontSize: '0.85rem', marginBottom: '0.5rem' },
  success: {
    background: '#e8f5e9', color: '#2e7d32',
    padding: '1rem', borderRadius: 4, textAlign: 'center', fontWeight: 600,
  },
};

export default ContactSellerModal;
