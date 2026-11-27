import type { CSSProperties, ReactNode } from "react";

/** Contract shared by every map provider (Yandex, Leaflet/OSM): pages talk to <MapView>, never to a vendor SDK. */
export interface MapPoint {
  id: string | number;
  lat: number;
  lon: number;
  color?: string;
  hint?: string;
  kind?: "dot" | "home" | "poi";
}

export interface MapBounds {
  bbox: [number, number, number, number]; // south, west, north, east
  zoom: number;
  center: [number, number];
}

export interface TrafficState {
  level: number | null; // Yandex "баллы" 0–10 for the city under the map centre
  timestamp: number | null; // unix seconds of the measurement
  shown: boolean;
}

export interface MapProps {
  center: [number, number];
  zoom?: number;
  points: MapPoint[];
  cluster?: boolean;
  selectedId?: string | number | null;
  onPointClick?: (id: string | number) => void;
  onBounds?: (b: MapBounds) => void;
  /** Live traffic layer — only providers that have one (Yandex) honour it. */
  traffic?: boolean;
  onTraffic?: (t: TrafficState) => void;
  circle?: { lat: number; lon: number; radius: number; dashed?: boolean } | null;
  /** When this value changes the viewport is fitted to the points (first load, filter changes ...). */
  fitKey?: string;
  className?: string;
  style?: CSSProperties;
  /** The page renders its own <MapSwitch inline /> (e.g. in a toolbar), so don't overlay one on the map. */
  hideSwitch?: boolean;
  /** Overlays rendered inside the map box (provider switch, badges). */
  children?: ReactNode;
}
