/* eslint-disable @typescript-eslint/no-explicit-any */
import { useEffect, useRef, useState, type CSSProperties } from "react";
import { YANDEX_KEY, loadYmaps } from "../services/ymaps";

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

interface Props {
  center: [number, number];
  zoom?: number;
  points: MapPoint[];
  cluster?: boolean;
  selectedId?: string | number | null;
  onPointClick?: (id: string | number) => void;
  onBounds?: (b: MapBounds) => void;
  traffic?: boolean;
  onTraffic?: (t: TrafficState) => void;
  circle?: { lat: number; lon: number; radius: number; dashed?: boolean } | null;
  /** When this value changes the viewport is fitted to the points (first load, filter changes ...). */
  fitKey?: string;
  className?: string;
  style?: CSSProperties;
}

export function YandexMap({ center, zoom = 12, points, cluster = false, selectedId, onPointClick, onBounds, traffic = false, onTraffic, circle, fitKey, className, style }: Props) {
  const el = useRef<HTMLDivElement>(null);
  const map = useRef<any>(null);
  const layer = useRef<any>(null);
  const marks = useRef<Map<string | number, any>>(new Map());
  const trafficP = useRef<any>(null);
  const circleObj = useRef<any>(null);
  const cb = useRef({ onPointClick, onBounds, onTraffic });
  cb.current = { onPointClick, onBounds, onTraffic };
  const [ready, setReady] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // create the map once
  useEffect(() => {
    let disposed = false;
    loadYmaps().then((ymaps) => {
      if (disposed || !el.current) return;
      const m = new ymaps.Map(el.current, { center, zoom, controls: [] }, { suppressMapOpenBlock: false });
      const emit = () => {
        const [[s, w], [n, e]] = m.getBounds();
        cb.current.onBounds?.({ bbox: [s, w, n, e], zoom: m.getZoom(), center: m.getCenter() });
      };
      m.controls.add("zoomControl", { position: { right: 12, bottom: 70 } });
      m.controls.add("fullscreenControl", { position: { right: 12, top: 12 } });
      m.events.add("boundschange", emit);
      layer.current = cluster
        ? new ymaps.Clusterer({ preset: "islands#invertedDarkBlueClusterIcons", groupByCoordinates: false, gridSize: 72, clusterDisableClickZoom: false })
        : new ymaps.GeoObjectCollection();
      m.geoObjects.add(layer.current);
      map.current = m;
      setReady(true);
      emit();
    }).catch((e: Error) => setError(e.message));
    return () => {
      disposed = true;
      map.current?.destroy();
      map.current = null;
      trafficP.current = null;
      circleObj.current = null;
      marks.current.clear();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // markers
  useEffect(() => {
    if (!ready) return;
    const ymaps = window.ymaps;
    layer.current.removeAll();
    marks.current.clear();
    const list = points.map((p) => {
      const pm = new ymaps.Placemark([p.lat, p.lon], { hintContent: p.hint ?? "" }, p.kind === "home"
        ? { preset: "islands#blueHomeIcon", zIndex: 1000 }
        : { preset: "islands#circleDotIcon", iconColor: p.color ?? "#172B4D" });
      pm.events.add("click", () => cb.current.onPointClick?.(p.id));
      marks.current.set(p.id, pm);
      return pm;
    });
    cluster ? layer.current.add(list) : list.forEach((pm) => layer.current.add(pm));
  }, [ready, points, cluster]);

  // highlight selection
  useEffect(() => {
    marks.current.forEach((pm, id) => {
      const on = id === selectedId;
      if (pm.options.get("preset") === "islands#blueHomeIcon") return;
      pm.options.set("preset", on ? "islands#circleIcon" : "islands#circleDotIcon");
      pm.options.set("zIndex", on ? 900 : 100);
    });
  }, [selectedId, points, ready]);

  // fit viewport
  useEffect(() => {
    if (!ready || !points.length) return;
    const m = map.current;
    if (points.length === 1) return void m.setCenter([points[0].lat, points[0].lon], zoom);
    const lats = points.map((p) => p.lat), lons = points.map((p) => p.lon);
    m.setBounds([[Math.min(...lats), Math.min(...lons)], [Math.max(...lats), Math.max(...lons)]], { checkZoomRange: true, zoomMargin: 40 });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, fitKey]);

  // re-centre when the subject changes (details page)
  useEffect(() => {
    if (ready) map.current.setCenter(center, zoom);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, center[0], center[1]]);

  // live traffic layer (Yandex)
  useEffect(() => {
    if (!ready) return;
    const ymaps = window.ymaps;
    if (!trafficP.current) {
      const p = new ymaps.traffic.provider.Actual({}, { infoLayerShown: true });
      const emit = () => cb.current.onTraffic?.({ level: p.state.get("level") ?? null, timestamp: p.state.get("timestamp") ?? null, shown: !!traffic });
      p.state.events.add("change", emit);
      trafficP.current = { p, emit };
    }
    trafficP.current.p.setMap(traffic ? map.current : null);
    trafficP.current.emit();
  }, [ready, traffic]);

  // radius circle
  useEffect(() => {
    if (!ready) return;
    if (circleObj.current) map.current.geoObjects.remove(circleObj.current);
    circleObj.current = null;
    if (circle) {
      circleObj.current = new window.ymaps.Circle([[circle.lat, circle.lon], circle.radius], {}, {
        fillColor: "#4776A822", strokeColor: "#4776A8", strokeWidth: 2, strokeStyle: circle.dashed ? "dash" : "solid", interactivityModel: "default#transparent",
      });
      map.current.geoObjects.add(circleObj.current);
    }
  }, [ready, circle?.lat, circle?.lon, circle?.radius, circle?.dashed]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className={`map-box ${className ?? ""}`} style={{ minHeight: 240, ...style }}>
      <div ref={el} className="ymap" />
      {!ready && !error && <div className="skeleton" style={{ position: "absolute", inset: 0, borderRadius: 0 }} />}
      {error && <div className="state" style={{ position: "absolute", inset: 0 }} role="alert"><p className="p">{error}</p></div>}
      {!YANDEX_KEY && ready && (
        <div className="map-badge" title="Задайте VITE_YANDEX_MAPS_API_KEY в .env (ключ «JavaScript API и HTTP Геокодер» из кабинета разработчика Яндекса).">
          Ключ Яндекс Карт не задан — тестовый режим
        </div>
      )}
    </div>
  );
}
