import React from 'react';
import { Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import { Listing } from '../../api/listings';

// Fix default marker icons for webpack
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: require('leaflet/dist/images/marker-icon-2x.png'),
  iconUrl: require('leaflet/dist/images/marker-icon.png'),
  shadowUrl: require('leaflet/dist/images/marker-shadow.png'),
});

interface Props {
  listing: Listing;
  onClick?: (listing: Listing) => void;
}

const ListingMarker: React.FC<Props> = ({ listing, onClick }) => {
  if (!listing.location_lat || !listing.location_lng) return null;

  return (
    <Marker position={[listing.location_lat, listing.location_lng]}>
      <Popup>
        <div style={{ minWidth: 200 }}>
          <strong>{listing.title}</strong>
          {listing.price && (
            <p style={{ margin: '0.25rem 0', color: '#2e7d32', fontWeight: 600 }}>
              ${Number(listing.price).toFixed(2)}
            </p>
          )}
          {listing.images[0] && (
            <img
              src={listing.images[0]}
              alt={listing.title}
              style={{ width: '100%', height: 100, objectFit: 'cover', borderRadius: 4 }}
            />
          )}
          {listing.source_url && (
            <a href={listing.source_url} target="_blank" rel="noopener noreferrer">
              View listing
            </a>
          )}
          {onClick && (
            <button
              onClick={() => onClick(listing)}
              style={{
                marginTop: '0.5rem',
                width: '100%',
                padding: '0.3rem',
                background: '#1976d2',
                color: '#fff',
                border: 'none',
                borderRadius: 4,
                cursor: 'pointer',
              }}
            >
              Add to Bundle
            </button>
          )}
        </div>
      </Popup>
    </Marker>
  );
};

export default ListingMarker;
