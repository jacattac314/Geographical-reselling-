import React from 'react';
import { MapContainer, TileLayer, Circle } from 'react-leaflet';
import { Listing } from '../../api/listings';
import ListingMarker from './ListingMarker';

interface Props {
  listings: Listing[];
  center: [number, number];
  radiusKm: number;
  onListingClick?: (listing: Listing) => void;
}

const MapView: React.FC<Props> = ({ listings, center, radiusKm, onListingClick }) => {
  return (
    <MapContainer
      center={center}
      zoom={12}
      style={{ height: '100%', width: '100%', minHeight: 400 }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <Circle
        center={center}
        radius={radiusKm * 1000}
        pathOptions={{ color: '#1976d2', fillColor: '#1976d2', fillOpacity: 0.05 }}
      />
      {listings.map((listing) =>
        listing.location_lat && listing.location_lng ? (
          <ListingMarker
            key={listing.id}
            listing={listing}
            onClick={onListingClick}
          />
        ) : null
      )}
    </MapContainer>
  );
};

export default MapView;
