import { useCallback, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ActiveTags } from "../components/ActiveTags";
import { EnvPill, SourceBadge, TrafficPill } from "../components/Badges";
import { FilterPanel } from "../components/FilterPanel";
import { Icon } from "../components/Icon";
import { FavoriteButton, ListingCard } from "../components/ListingCard";
import { SellerStrip } from "../components/SellerStrip";
import { EmptyState, ErrorState } from "../components/States";
import { MapSwitch, MapView } from "../components/MapView";
import type { MapBounds, MapPoint, TrafficState } from "../types/map";
import { useMapProvider } from "../services/mapConfig";
import { useApi, useDebounced } from "../hooks/useApi";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import { fmtNum, fmtPrice, priceSuffix, roomsLabel } from "../utils/format";
import { ENV_COLOR } from "../utils/labels";

const KZ_CENTER: [number, number] = [43.2389, 76.9455];

function Preview({ id, onClose }: { id: number; onClose: () => void }) {
  const nav = useNavigate();
  const card = useApi(async (s) => (await api.batch([id], s))[0], `pv:${id}`);
  const c = card.data;
  return (
    <div className="preview" role="dialog" aria-label="Предпросмотр объекта">
      <button className="preview-close" aria-label="Закрыть" onClick={onClose}><Icon name="x" /></button>
      {card.loading && !c && <div className="skeleton" style={{ height: 260, borderRadius: 0 }} />}
      {card.error && <div style={{ padding: 16 }}><ErrorState message={card.error} onRetry={card.reload} /></div>}
      {c && (
        <>
          <div className="photo" style={{ cursor: "pointer" }} onClick={() => nav(`/property/${c.id}`)}>
            <FavoriteButton id={c.id} />
            {c.image ? <img src={c.image} alt={c.title} referrerPolicy="no-referrer" loading="lazy" /> : <div className="ph-empty">Нет фото</div>}
          </div>
          <SellerStrip seller={c.seller} />
          <div style={{ padding: "12px 16px 14px", display: "grid", gap: 8, cursor: "pointer" }} onClick={() => nav(`/property/${c.id}`)} role="link" tabIndex={0}
            onKeyDown={(e) => e.key === "Enter" && nav(`/property/${c.id}`)}>
            <div className="between"><b className="h4 num">{fmtPrice(c.price, c.currency)}{priceSuffix(c.tx)}</b><span className="xs">{c.rooms != null && `${roomsLabel(c.rooms)} комн. · `}{c.area_total ? `${c.area_total} м²` : ""}</span></div>
            <div className="sm">{c.address ?? c.city}</div>
            <div className="card-status"><EnvPill level={c.env_level} /><TrafficPill level={c.traffic_level} /></div>
            <div className="between"><SourceBadge source={c.source} /><span className="link-arrow" style={{ fontSize: 13 }}>Подробнее<Icon name="arrow" /></span></div>
          </div>
        </>
      )}
    </div>
  );
}

export default function MapPage() {
  const f = useFilters();
  const [drawer, setDrawer] = useState(false);
  const [bounds, setBounds] = useState<MapBounds | null>(null);
  const [follow, setFollow] = useState(true);
  const [traffic, setTraffic] = useState(false);
  const [live, setLive] = useState<TrafficState | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [page, setPage] = useState(1);
  const meta = useApi((s) => api.meta(s), "meta");
  const facets = useApi((s) => api.facets(s), "facets");
  const nav = useNavigate();
  const sources = meta.data?.sources ?? [];

  const bboxStr = useDebounced(bounds ? bounds.bbox.map((n) => n.toFixed(5)).join(",") : undefined, 450);
  const [truncatedNeedsBbox, setTruncated] = useState(false);

  // markers: all matching listings (clustered locally); bbox is added only if the result exceeds the marker cap
  const markersKey = `m:${f.key}:${truncatedNeedsBbox ? bboxStr : ""}`;
  const markers = useApi(async (s) => {
    const r = await api.markers(f.apiParams({}, truncatedNeedsBbox && bboxStr && !f.filters.bbox ? { bbox: bboxStr } : {}), s);
    setTruncated(r.truncated);
    return r;
  }, markersKey);

  // list on the right follows the visible map area
  const area = follow && bboxStr && !f.filters.bbox ? bboxStr : undefined;
  const listKey = `l:${f.key}:${area}:${page}`;
  const list = useApi((s) => api.listings(f.apiParams({}, { bbox: area, page, per_page: 20 }), s), listKey);

  const points = useMemo<MapPoint[]>(() => (markers.data?.items ?? []).map((m) => ({
    id: m.id, lat: m.lat, lon: m.lon, color: ENV_COLOR[m.env ?? "na"],
    hint: `${fmtPrice(m.price, m.currency)}${m.rooms != null ? ` · ${roomsLabel(m.rooms)} комн.` : ""}${m.area ? ` · ${m.area} м²` : ""}${m.approx ? " · примерно" : ""}`,
  })), [markers.data]);

  const onBounds = useCallback((b: MapBounds) => { setBounds(b); setPage(1); }, []);
  const labels = Object.fromEntries(sources.map((s) => [s.key, s.label]));
  const { liveTraffic } = useMapProvider();
  const time = live?.timestamp ? new Date(live.timestamp * 1000).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }) : null;

  return (
    <div className="map-page">
      <div className={`drawer-backdrop${drawer ? " is-open" : ""}`} onClick={() => setDrawer(false)} />
      <div className={`map-side${drawer ? " is-open" : ""}`}>
        <FilterPanel value={f.filters} facets={facets.data} sources={sources} onApply={(n) => f.apply(n)} onReset={f.reset} onClose={() => setDrawer(false)} />
      </div>

      <div className="map-main">
        <MapView hideSwitch center={KZ_CENTER} zoom={11} points={points} cluster selectedId={selected} onPointClick={(id) => setSelected(Number(id))}
          onBounds={onBounds} traffic={traffic && liveTraffic} onTraffic={setLive} fitKey={f.key + ":" + (markers.data?.total ?? "")} />
        <div className="map-layer-bar" style={{ flexDirection: "column", alignItems: "flex-start" }}>
          <div className="row gap-8 wrapflex">
          <div className="viewtog" role="group" aria-label="Вид"><Link to={`/search${f.search}`}><Icon name="grid" />Список</Link><span className="is-on"><Icon name="pin" />Карта</span></div>
          <button className="btn btn--ghost btn--sm map-fab" onClick={() => setDrawer(true)}><Icon name="sliders" />Фильтры</button>
          <MapSwitch inline />
          {liveTraffic && <button className={`chip${traffic ? " chip--on" : ""}`} aria-pressed={traffic} onClick={() => setTraffic(!traffic)}><Icon name="car" />Пробки Яндекса{traffic && live?.level != null ? ` · ${live.level} балл. ${time ?? ""}` : ""}</button>}
          <label className="chip" style={{ cursor: "pointer" }}>
            <input type="checkbox" className="sr" checked={follow} onChange={(e) => { setFollow(e.target.checked); setPage(1); }} />
            <Icon name={follow ? "check" : "target"} />Список по области карты
          </label>
          {bboxStr && <button className="chip chip--teal" onClick={() => nav(`/search${f.search}${f.search ? "&" : "?"}bbox=${bboxStr}`)} title="Открыть список только для видимой области — область сохранится как фильтр"><Icon name="search" />Искать в этой области</button>}
          </div>
          <ActiveTags filters={f.filters} sourceLabels={labels} onChange={(n) => f.apply(n)} onReset={f.reset} />
        </div>
        <div className="map-badge" style={{ bottom: 30, left: 10 }}>
          {markers.error ? "Ошибка загрузки маркеров" : markers.loading ? "Загрузка маркеров…" : `На карте ${fmtNum(markers.data?.items.length ?? 0)} из ${fmtNum(markers.data?.total ?? 0)}${markers.data?.truncated ? " (лимит — приблизьте карту)" : ""} · цвет точки — экология района`}
        </div>
        {selected != null && <Preview id={selected} onClose={() => setSelected(null)} />}
      </div>

      <aside className="map-list" aria-label="Объекты в области" aria-live="polite">
        <div className="between"><b className="h4">{list.data ? `${fmtNum(list.data.total)} в области` : "Объекты"}</b>
          <span className="xs">{area ? "по видимой области" : "по фильтрам"}</span></div>
        {list.error && <ErrorState message={list.error} onRetry={list.reload} />}
        {list.data && !list.data.items.length && <EmptyState title="В этой области ничего нет" text="Сдвиньте карту, отдалите её или смягчите фильтры." />}
        {list.data?.items.map((it) => (
          <ListingCard key={it.id} item={it} compact />
        ))}
        {list.data && list.data.page < list.data.pages && <button className="btn btn--ghost" onClick={() => setPage(page + 1)}>Следующие 20</button>}
        {page > 1 && <button className="btn btn--quiet btn--sm" onClick={() => setPage(page - 1)}>Предыдущие 20</button>}
      </aside>
    </div>
  );
}
