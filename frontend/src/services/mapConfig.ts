// Which map the UI draws. VITE_MAP_PROVIDER = "yandex" | "osm" | "auto" (default).
//   auto  → Yandex when VITE_YANDEX_MAPS_API_KEY is set, otherwise OpenStreetMap (no key needed); the visitor can switch.
//   yandex / osm → fixed, no switch shown.
import { useSyncExternalStore } from "react";
import { YANDEX_KEY } from "./ymaps";

export type MapProvider = "yandex" | "osm";

const ENV: string = import.meta.env.VITE_MAP_PROVIDER ?? "auto";
const STORE = "qonys.map";

export const CAN_SWITCH = ENV !== "yandex" && ENV !== "osm";
/** Raster tiles for the OSM provider. The default is OSM's volunteer-run server: fine for development and light traffic;
 *  for a production site set VITE_MAP_TILES_URL to a tile provider you have an account with (MapTiler, Stadia, Thunderforest, own server). */
export const TILES_URL: string = import.meta.env.VITE_MAP_TILES_URL || "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
export const TILES_ATTRIBUTION: string = import.meta.env.VITE_MAP_TILES_ATTRIBUTION
  || '© участники <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap</a>';

const fallback = (): MapProvider => (ENV === "yandex" || ENV === "osm" ? ENV : YANDEX_KEY ? "yandex" : "osm");

function read(): MapProvider {
  if (!CAN_SWITCH) return fallback();
  try {
    const v = localStorage.getItem(STORE);
    return v === "yandex" || v === "osm" ? v : fallback();
  } catch {
    return fallback();
  }
}

let current = read();
const listeners = new Set<() => void>();

export function setMapProvider(p: MapProvider) {
  if (!CAN_SWITCH || p === current) return;
  current = p;
  try { localStorage.setItem(STORE, p); } catch { /* private mode: the choice just isn't remembered */ }
  listeners.forEach((l) => l());
}

export function useMapProvider(): { provider: MapProvider; liveTraffic: boolean } {
  const provider = useSyncExternalStore((cb) => { listeners.add(cb); return () => listeners.delete(cb); }, () => current);
  return { provider, liveTraffic: provider === "yandex" };
}
