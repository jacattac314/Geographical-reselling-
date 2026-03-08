import client from './client';
import { Listing } from './listings';

export interface Bundle {
  id: number;
  creator_user_id: number;
  title: string;
  description?: string;
  created_at: string;
  updated_at: string;
  estimated_value?: number;
  status: string;
  items?: BundleItem[];
}

export interface BundleItem {
  bundle_id: number;
  listing_id: number;
  role?: string;
  added_at: string;
  listing?: Listing;
}

export interface BundleSuggestion {
  listings: Listing[];
  category_name: string;
  individual_total: number;
  estimated_bundle_value: number;
  profit_margin: number;
  compatibility_score: number;
}

export async function getBundles(): Promise<Bundle[]> {
  const resp = await client.get<Bundle[]>('/bundles');
  return resp.data;
}

export async function getBundleSuggestions(): Promise<BundleSuggestion[]> {
  const resp = await client.get<BundleSuggestion[]>('/bundles/suggestions');
  return resp.data;
}

export async function getBundle(id: number): Promise<Bundle> {
  const resp = await client.get<Bundle>(`/bundles/${id}`);
  return resp.data;
}

export async function createBundle(title: string, description?: string): Promise<Bundle> {
  const resp = await client.post<Bundle>('/bundles', { title, description });
  return resp.data;
}

export async function updateBundle(
  id: number,
  data: { title?: string; description?: string; status?: string }
): Promise<Bundle> {
  const resp = await client.patch<Bundle>(`/bundles/${id}`, data);
  return resp.data;
}

export async function deleteBundle(id: number): Promise<void> {
  await client.delete(`/bundles/${id}`);
}

export async function addItemToBundle(
  bundleId: number,
  listingId: number,
  role?: string
): Promise<BundleItem> {
  const resp = await client.post<BundleItem>(`/bundles/${bundleId}/items`, {
    listing_id: listingId,
    role: role || 'complement',
  });
  return resp.data;
}

export async function removeItemFromBundle(bundleId: number, listingId: number): Promise<void> {
  await client.delete(`/bundles/${bundleId}/items/${listingId}`);
}
