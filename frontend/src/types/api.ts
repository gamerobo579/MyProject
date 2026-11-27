// Mirrors backend/app/schemas/listing.py
export type Level = "low" | "mid" | "high";

export interface Seller {
  name: string | null;
  type: string | null;
  phone: string | null;
  phone_policy: string | null; // public | hidden_by_source | null
  email: string | null;
  agency: string | null;
}

export interface Freshness {
  status: "active" | "removed";
  state: "verified" | "outdated" | "source_unavailable" | "removed";
  stale: boolean;
  published_at: string | null;
  source_updated_at: string | null;
  last_verified_at: string | null;
  first_seen_at: string | null;
}

export interface InfraChip {
  key: string;
  label: string;
  name: string | null;
  distance_m: number;
}

export interface Card {
  id: number;
  title: string;
  tx: string;
  property_type: string;
  price: number | null;
  currency: string;
  price_kzt: number | null;
  price_per_m2: number | null;
  city: string | null;
  district: string | null;
  address: string | null;
  rooms: number | null;
  area_total: number | null;
  floor: number | null;
  floors_total: number | null;
  image: string | null;
  seller: Seller;
  source: { key: string; label: string; listing_id: string };
  env_level: Level | null;
  traffic_level: Level | null;
  infra_score: number | null;
  infra_chips: InfraChip[];
  lat: number | null;
  lon: number | null;
  geo_precision: string;
  freshness: Freshness;
}

export interface Factor {
  key: string;
  label: string;
  value: number | string;
  unit: string;
  kind: "measured" | "modeled" | "osm";
  note: string;
}

export interface EnvData {
  level: Level | null;
  basis: "measured" | "modeled" | "none";
  pm25?: number | null;
  pm10?: number | null;
  factors: Factor[];
  sources: { name: string; url: string; license: string }[];
  updated_at: string;
  explanation: string;
}

export interface RoadInfo {
  name: string | null;
  class: string;
  distance_m: number;
}

export interface TrafficData {
  level: Level | null;
  kind: "road_network";
  roads: RoadInfo[];
  updated_at: string;
  note: string;
}

export interface Detail extends Card {
  description: string | null;
  images: { s?: string; m?: string; l?: string }[];
  neighborhood: string | null;
  street: string | null;
  house_number: string | null;
  area_living: number | null;
  area_kitchen: number | null;
  area_land: number | null;
  material: string | null;
  build_year: number | null;
  condition: string | null;
  bathroom: string | null;
  balcony: boolean | null;
  furniture: boolean | null;
  parking: boolean | null;
  elevator: boolean | null;
  extra: Record<string, unknown> | null;
  env: EnvData | null;
  traffic: TrafficData | null;
  infra: Record<string, { name: string | null; distance_m: number }> | null;
  geo_source: string | null;
}

export interface Page {
  items: Card[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

export interface Marker {
  id: number;
  lat: number;
  lon: number;
  price: number | null;
  currency: string;
  rooms: number | null;
  area: number | null;
  env: Level | null;
  traffic: Level | null;
  approx: boolean;
}

export interface MarkerPage {
  items: Marker[];
  total: number;
  truncated: boolean;
}

export interface PoiItem {
  name: string | null;
  lat: number;
  lon: number;
  distance_m: number;
}

export interface Surroundings {
  available: boolean;
  reason?: string;
  center?: { lat: number; lon: number };
  precision?: string;
  approximate?: boolean;
  radius_m?: number;
  categories?: { key: string; label: string; count_1km: number; items: PoiItem[] }[];
  roads?: RoadInfo[];
  attribution?: string;
}

export interface SourceInfo {
  key: string;
  label: string;
  domain: string;
  access: string;
  state: "active" | "disabled" | "requires_authorization";
  detail: string;
  active_listings: number;
  last_attempt_at: string | null;
  last_success_at: string | null;
  last_error: string | null;
  last_stats: Record<string, number> | null;
}

export interface Meta {
  sources: SourceInfo[];
  total_active: number;
  last_success_at: string | null;
  usd_kzt: { rate: number; date: string | null; source: string } | null;
  stale_after_hours: number;
  sync_interval_min: number | null; // null = background sync disabled on this server
  methodology: {
    pm25_thresholds: { high_max: number; mid_max: number };
    pm10_thresholds: { high_max: number; mid_max: number };
    industry_penalty_m: number;
    sensor_radius_m: number;
    walk_m: number;
    traffic_rules: { classes: string[]; within_m: number; level: Level }[];
  };
}

export interface Facets {
  cities: { name: string; count: number }[];
  districts: { city: string; name: string; count: number }[];
  types: Record<string, number>;
  tx: Record<string, number>;
  price_kzt: { min: number | null; max: number | null };
  env: Record<string, number>;
  traffic: Record<string, number>;
  material: string[];
  condition: string[];
}

export interface User {
  id: number;
  email: string;
  name: string | null;
}
