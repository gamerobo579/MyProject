import { useMemo, useState } from "react";
import { Icon } from "./Icon";
import { Spinner } from "./States";
import { MapView } from "./MapView";
import { useMapProvider } from "../services/mapConfig";
import type { MapPoint, TrafficState } from "../types/map";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import type { Detail } from "../types/api";
import { fmtDist } from "../utils/format";
import { CATEGORY_COLOR, CATEGORY_ICON, ROAD_LABEL } from "../utils/labels";

const DEFAULT_ON = ["school", "kindergarten", "grocery", "pharmacy", "transit", "park"];

/** "Расположение и окружение": Yandex map + OSM objects with distances computed on the backend. */
export function SurroundingsSection({ l, trafficOn, setTrafficOn, onTraffic }: {
  l: Detail; trafficOn: boolean; setTrafficOn: (b: boolean) => void; onTraffic: (t: TrafficState) => void;
}) {
  const { liveTraffic } = useMapProvider();
  const sr = useApi((s) => api.surroundings(l.id, s), `sr:${l.id}`);
  const [on, setOn] = useState<Set<string>>(new Set(DEFAULT_ON));
  const [open, setOpen] = useState<string | null>(null);
  const hasGeo = l.lat != null && l.lon != null && l.geo_precision !== "none";
  const approx = l.geo_precision === "street" || l.geo_precision === "approximate";

  const points = useMemo<MapPoint[]>(() => {
    if (!hasGeo) return [];
    const pts: MapPoint[] = [{ id: "home", lat: l.lat!, lon: l.lon!, kind: "home", hint: approx ? "Примерное расположение" : l.address ?? l.title }];
    sr.data?.categories?.forEach((c) => {
      if (on.has(c.key)) c.items.forEach((it, i) => pts.push({ id: `${c.key}${i}`, lat: it.lat, lon: it.lon, color: CATEGORY_COLOR[c.key], kind: "poi",
        hint: `${c.label}: ${it.name ?? "без названия"} — ${fmtDist(it.distance_m)}` }));
    });
    return pts;
  }, [hasGeo, l, approx, sr.data, on]);

  if (!hasGeo) return (
    <section className="detail-sec" id="location">
      <h2 className="h3">Расположение</h2>
      <div className="note note--warn mt-12"><Icon name="alert" /><span>У этого объявления нет координат, поэтому карта и окружение не показываются. Мы не подставляем «примерные» точки.</span></div>
    </section>
  );

  return (
    <section className="detail-sec" id="location">
      <div className="sec-head">
        <div><h2 className="h3">Расположение и окружение</h2>
          <p className="sm mt-8">{l.address ?? l.city}</p></div>
        <span className={`pill ${approx ? "pill--warn" : "pill--soft"}`}>
          {l.geo_precision === "building" || l.geo_precision === "exact" ? "Координаты дома" : "Приблизительное расположение"}
        </span>
      </div>
      {approx && <div className="note note--warn" style={{ marginBottom: 12 }}><Icon name="alert" /><span>Точный адрес не определён — маркер показывает район улицы, а не вход в дом. Расстояния ориентировочные.</span></div>}

      <div className="infra-layout">
        <div className="infra-list" role="list">
          {sr.loading && <div style={{ padding: 16 }}><Spinner label="Загружаем объекты из OpenStreetMap (первый раз — до минуты)…" /></div>}
          {sr.error && <div className="note note--err"><Icon name="alert" /><span>{sr.error} <button className="link-arrow" onClick={sr.reload}>Повторить</button></span></div>}
          {sr.data && !sr.data.available && <div className="note note--warn"><Icon name="alert" /><span>{sr.data.reason}</span></div>}
          {sr.data?.categories?.map((c) => {
            const nearest = c.items[0];
            const active = on.has(c.key);
            return (
              <div key={c.key} className={`infra-cat${active ? " is-on" : ""}`} role="listitem">
                <button className="infra-cat-h" aria-expanded={open === c.key} onClick={() => setOpen(open === c.key ? null : c.key)}>
                  <span className="infra-ico"><Icon name={CATEGORY_ICON[c.key]} /></span>
                  <span className="grow"><b style={{ color: "var(--navy)", fontSize: 14 }}>{c.label}</b>
                    <div className="xs">{nearest ? `${nearest.name ?? "без названия"} — ${fmtDist(nearest.distance_m)}` : "в радиусе 1,5 км не найдено"}</div></span>
                  <span className="xs num">{c.count_1km} ≤ 1 км</span>
                </button>
                <div className="row gap-8 mt-8" style={{ paddingLeft: 40 }}>
                  <label className="check" style={{ padding: 0, fontSize: 12.5 }}>
                    <input type="checkbox" checked={active} disabled={!c.items.length}
                      onChange={() => setOn((s) => { const n = new Set(s); n.has(c.key) ? n.delete(c.key) : n.add(c.key); return n; })} />
                    <span className="box"><Icon name="check" /></span>показать на карте
                  </label>
                </div>
                {open === c.key && !!c.items.length && (
                  <div className="infra-items">
                    {c.items.map((it, i) => <div className="infra-item" key={i}><span>{it.name ?? "без названия"}</span><b>{fmtDist(it.distance_m)}</b></div>)}
                  </div>
                )}
              </div>
            );
          })}
          {!!sr.data?.roads?.length && (
            <div className="infra-cat">
              <div className="infra-cat-h"><span className="infra-ico"><Icon name="car" /></span>
                <span className="grow"><b style={{ color: "var(--navy)", fontSize: 14 }}>Важные дороги</b>
                  <div className="infra-items" style={{ paddingLeft: 0 }}>
                    {sr.data.roads.map((r, i) => <div className="infra-item" key={i}><span>{r.name ?? "без названия"} · {ROAD_LABEL[r.class] ?? r.class}</span><b>{fmtDist(r.distance_m)}</b></div>)}
                  </div></span></div>
            </div>
          )}
        </div>

        <div>
          <div className="chipset" style={{ marginBottom: 10 }}>
            {liveTraffic && <button className={`chip chip--sm${trafficOn ? " chip--on" : ""}`} aria-pressed={trafficOn} onClick={() => setTrafficOn(!trafficOn)}><Icon name="car" />Пробки Яндекса</button>}
          </div>
          <MapView style={{ height: 520 }} center={[l.lat!, l.lon!]} zoom={15} points={points} selectedId="home" traffic={trafficOn && liveTraffic} onTraffic={onTraffic}
            circle={{ lat: l.lat!, lon: l.lon!, radius: approx ? 400 : 1000, dashed: approx }} />
          <p className="xs mt-8">{sr.data?.attribution ?? "Объекты: © участники OpenStreetMap (ODbL). Расстояния — по прямой."} Круг — {approx ? "область неопределённости 400 м" : "радиус 1 км"}.</p>
        </div>
      </div>
    </section>
  );
}
