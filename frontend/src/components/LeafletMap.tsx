import L from "leaflet";
import "leaflet.markercluster";
import "leaflet/dist/leaflet.css";
import "leaflet.markercluster/dist/MarkerCluster.css";
import { useEffect, useRef, useState } from "react";
import { TILES_ATTRIBUTION, TILES_URL } from "../services/mapConfig";
import type { MapPoint, MapProps } from "../types/map";

const icon = (p: MapPoint, selected: boolean) => p.kind === "home"
  ? L.divIcon({ className: "lf-ico", html: '<span class="lf-home"></span>', iconSize: [26, 26], iconAnchor: [13, 13] })
  : L.divIcon({ className: "lf-ico", html: `<span class="lf-dot${selected ? " is-sel" : ""}" style="background:${p.color ?? "#172B4D"}"></span>`,
    iconSize: [22, 22], iconAnchor: [11, 11] });

/** OpenStreetMap provider (Leaflet). Same props as the Yandex map; has no live-traffic layer. */
export default function LeafletMap({ center, zoom = 12, points, cluster = false, selectedId, onPointClick, onBounds, circle, fitKey, className, style, children }: MapProps) {
  const el = useRef<HTMLDivElement>(null);
  const map = useRef<L.Map | null>(null);
  const layer = useRef<L.FeatureGroup | null>(null);
  const marks = useRef<Map<string | number, { m: L.Marker; p: MapPoint }>>(new Map());
  const circleObj = useRef<L.Circle | null>(null);
  const cb = useRef({ onPointClick, onBounds });
  cb.current = { onPointClick, onBounds };
  const sel = useRef(selectedId);
  sel.current = selectedId;
  const [ready, setReady] = useState(false);

  // create the map once
  useEffect(() => {
    if (!el.current) return;
    const m = L.map(el.current, { center, zoom, zoomControl: false, worldCopyJump: false });
    L.tileLayer(TILES_URL, { attribution: TILES_ATTRIBUTION, maxZoom: 19 }).addTo(m);
    L.control.zoom({ position: "bottomright" }).addTo(m);
    const emit = () => {
      const b = m.getBounds(), c = m.getCenter();
      cb.current.onBounds?.({ bbox: [b.getSouth(), b.getWest(), b.getNorth(), b.getEast()], zoom: m.getZoom(), center: [c.lat, c.lng] });
    };
    m.on("moveend", emit);
    const ro = new ResizeObserver(() => m.invalidateSize());        // drawer / layout changes
    ro.observe(el.current);
    layer.current = (cluster
      ? L.markerClusterGroup({
        showCoverageOnHover: false, maxClusterRadius: 60,
        iconCreateFunction: (c) => L.divIcon({ className: "lf-ico", html: `<span class="lf-cluster">${c.getChildCount()}</span>`, iconSize: [38, 38] }),
      })
      : L.featureGroup()).addTo(m);
    map.current = m;
    setReady(true);
    emit();
    return () => {
      ro.disconnect();
      m.remove();
      map.current = layer.current = circleObj.current = null;
      marks.current.clear();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // markers
  useEffect(() => {
    if (!ready || !layer.current) return;
    layer.current.clearLayers();
    marks.current.clear();
    const list = points.map((p) => {
      const m = L.marker([p.lat, p.lon], { icon: icon(p, p.id === sel.current), zIndexOffset: p.kind === "home" ? 1000 : 0, keyboard: true, title: p.hint });
      if (p.hint) m.bindTooltip(p.hint, { direction: "top", offset: [0, -8] });
      m.on("click", () => cb.current.onPointClick?.(p.id));
      marks.current.set(p.id, { m, p });
      return m;
    });
    if (cluster) (layer.current as L.MarkerClusterGroup).addLayers(list);
    else list.forEach((m) => layer.current!.addLayer(m));
  }, [ready, points, cluster]);

  // highlight selection
  useEffect(() => {
    marks.current.forEach(({ m, p }, id) => {
      if (p.kind === "home") return;
      m.setIcon(icon(p, id === selectedId));
      m.setZIndexOffset(id === selectedId ? 900 : 0);
    });
  }, [selectedId, points, ready]);

  // fit viewport
  useEffect(() => {
    if (!ready || !points.length || !map.current) return;
    if (points.length === 1) return void map.current.setView([points[0].lat, points[0].lon], zoom);
    const lats = points.map((p) => p.lat), lons = points.map((p) => p.lon);
    map.current.fitBounds([[Math.min(...lats), Math.min(...lons)], [Math.max(...lats), Math.max(...lons)]], { padding: [40, 40], maxZoom: 16 });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, fitKey]);

  // re-centre when the subject changes (details page) — not on the first `ready`, or it would cancel the fit above
  const shown = useRef(center);
  useEffect(() => {
    if (!ready || (shown.current[0] === center[0] && shown.current[1] === center[1])) return;
    shown.current = center;
    map.current?.setView(center, zoom);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ready, center[0], center[1]]);

  // radius circle
  useEffect(() => {
    if (!ready || !map.current) return;
    circleObj.current?.remove();
    circleObj.current = circle
      ? L.circle([circle.lat, circle.lon], { radius: circle.radius, color: "#4776A8", weight: 2, fillColor: "#4776A8", fillOpacity: 0.13, dashArray: circle.dashed ? "6 6" : undefined, interactive: false }).addTo(map.current)
      : null;
  }, [ready, circle?.lat, circle?.lon, circle?.radius, circle?.dashed]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className={`map-box ${className ?? ""}`} style={{ minHeight: 240, ...style }}>
      <div ref={el} className="ymap" />
      {!ready && <div className="skeleton" style={{ position: "absolute", inset: 0, borderRadius: 0 }} />}
      {children}
    </div>
  );
}
