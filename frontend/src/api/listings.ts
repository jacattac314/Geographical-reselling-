import client from './client';

export interface Listing {
  id: number;
  title: string;
  description?: string;
  price?: number;
  is_negotiable: boolean;
  location_lat?: number;
  location_lng?: number;
  marketplace_source: string;
  external_id?: string;
  source_url?: string;
  images: string[];
  category_id?: number;
  status: string;
  extracted_tags: Record<string, any>;
  cv_labels: string[];
  ingested_at: string;
}

export interface ListingFilters {
  lat?: number;
  lng?: number;
  radius_km?: number;
  category_id?: number;
  min_price?: number;
  max_price?: number;
  page?: number;
  limit?: number;
}

export async function getListings(filters: ListingFilters): Promise<Listing[]> {
  const params: Record<string, any> = {};
  if (filters.lat !== undefined) params.lat = filters.lat;
  if (filters.lng !== undefined) params.lng = filters.lng;
  if (filters.radius_km !== undefined) params.radius_km = filters.radius_km;
  if (filters.category_id !== undefined) params.category_id = filters.category_id;
  if (filters.min_price !== undefined) params.min_price = filters.min_price;
  if (filters.max_price !== undefined) params.max_price = filters.max_price;
  if (filters.page !== undefined) params.page = filters.page;
  if (filters.limit !== undefined) params.limit = filters.limit;

  const resp = await client.get<Listing[]>('/listings', { params });
  return resp.data;
}

export async function getListing(id: number): Promise<Listing> {
  const resp = await client.get<Listing>(`/listings/${id}`);
  return resp.data;
}

export async function triggerIngest(query: string, lat: number, lng: number, radius_km: number) {
  const resp = await client.post('/ingest/ebay', { query, lat, lng, radius_km });
  return resp.data;
}
