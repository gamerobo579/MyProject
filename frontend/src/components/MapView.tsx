import { Component, lazy, Suspense, type ReactNode } from "react";
import { CAN_SWITCH, setMapProvider, useMapProvider } from "../services/mapConfig";
import type { MapProps } from "../types/map";
import { YandexMap } from "./YandexMap";

const LeafletMap = lazy(() => import("./LeafletMap"));            // Leaflet is only downloaded when OSM is the active provider

/** Provider switch, also reused where the UI explains what only one provider can do. */
export function MapSwitch({ inline = false }: { inline?: boolean }) {
  const { provider } = useMapProvider();
  if (!CAN_SWITCH) return null;
  return (
    <div className={`map-prov${inline ? " map-prov--inline" : ""}`} role="group" aria-label="Карта">
      {([["yandex", "Яндекс"], ["osm", "OpenStreetMap"]] as const).map(([p, label]) => (
        <button key={p} aria-pressed={provider === p} className={provider === p ? "is-on" : ""} onClick={() => setMapProvider(p)}>{label}</button>
      ))}
    </div>
  );
}

/** A map SDK failure (blocked script, WebGL/tiles error, a vendor bug) must degrade to a message, never blank the whole page. */
class MapBoundary extends Component<{ children: ReactNode; className?: string; style?: MapProps["style"] }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className={`map-box ${this.props.className ?? ""}`} style={{ minHeight: 240, ...this.props.style }}>
        <div className="state" style={{ position: "absolute", inset: 0 }} role="alert">
          <p className="p">Карта не загрузилась. Остальные данные на странице доступны.</p>
          <button className="btn btn--ghost btn--sm" onClick={() => this.setState({ error: null })}>Повторить</button>
          <MapSwitch />
        </div>
      </div>
    );
  }
}

/** The one map component pages use. Picks Yandex or OpenStreetMap (Leaflet) from config / the visitor's choice. */
export function MapView(props: MapProps) {
  const { provider } = useMapProvider();
  const { hideSwitch, ...mapProps } = props;
  const withSwitch = <>{props.children}{!hideSwitch && <MapSwitch />}</>;
  return (
    <MapBoundary key={provider} className={props.className} style={props.style}>
      {provider === "yandex"
        ? <YandexMap {...mapProps}>{withSwitch}</YandexMap>
        : (
          <Suspense fallback={<div className={`map-box ${props.className ?? ""}`} style={{ minHeight: 240, ...props.style }}><div className="skeleton" style={{ position: "absolute", inset: 0, borderRadius: 0 }} /></div>}>
            <LeafletMap {...mapProps}>{withSwitch}</LeafletMap>
          </Suspense>
        )}
    </MapBoundary>
  );
}
