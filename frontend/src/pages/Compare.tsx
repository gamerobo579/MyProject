import { Link } from "react-router-dom";
import { EnvPill, SourceBadge, TrafficPill } from "../components/Badges";
import { Icon } from "../components/Icon";
import { CardsSkeleton, EmptyState, ErrorState } from "../components/States";
import { useApi } from "../hooks/useApi";
import { useCompare, MAX_COMPARE } from "../hooks/useCompare";
import { api } from "../services/api";
import type { Detail } from "../types/api";
import { fmtArea, fmtDist, fmtNum, fmtPhone, fmtPrice, priceSuffix, roomsLabel } from "../utils/format";
import { MATERIAL_LABEL, SELLER_LABEL, TYPE_LABEL } from "../utils/labels";

type Better = "low" | "high" | undefined;
interface Row { label: string; get: (l: Detail) => number | string | null; show?: (l: Detail) => React.ReactNode; better?: Better }

const LEVEL_RANK: Record<string, number> = { low: 0, mid: 1, high: 2 };
const dist = (key: string) => (l: Detail) => l.infra?.[key]?.distance_m ?? null;
const INFRA: [string, string][] = [["school", "Школа"], ["kindergarten", "Детский сад"], ["grocery", "Магазин"], ["pharmacy", "Аптека"], ["hospital", "Клиника"], ["transit", "Остановка"], ["park", "Парк"]];

const ROWS: Row[] = [
  { label: "Цена", get: (l) => l.price_kzt, show: (l) => <b>{fmtPrice(l.price, l.currency)}{priceSuffix(l.tx)}</b>, better: "low" },
  { label: "Цена за м²", get: (l) => l.price_per_m2, show: (l) => (l.price_per_m2 ? `${fmtNum(l.price_per_m2)} ₸` : "—"), better: "low" },
  { label: "Площадь", get: (l) => l.area_total, show: (l) => fmtArea(l.area_total), better: "high" },
  { label: "Комнаты", get: (l) => l.rooms, show: (l) => roomsLabel(l.rooms) },
  { label: "Этаж", get: (l) => (l.floor != null ? `${l.floor}${l.floors_total ? ` из ${l.floors_total}` : ""}` : null) },
  { label: "Год постройки", get: (l) => l.build_year, better: "high" },
  { label: "Материал дома", get: (l) => (l.material ? MATERIAL_LABEL[l.material] ?? l.material : null) },
  { label: "Состояние", get: (l) => l.condition },
  { label: "Тип", get: (l) => TYPE_LABEL[l.property_type] ?? l.property_type },
  { label: "Источник", get: (l) => l.source.label, show: (l) => <SourceBadge source={l.source} plain /> },
  { label: "Продавец", get: (l) => (l.seller.type ? SELLER_LABEL[l.seller.type] ?? l.seller.type : null), show: (l) => `${l.seller.name ?? "—"}${l.seller.type ? ` · ${SELLER_LABEL[l.seller.type] ?? l.seller.type}` : ""}` },
  { label: "Телефон", get: (l) => l.seller.phone, show: (l) => (l.seller.phone ? <a className="phone-link" href={`tel:${l.seller.phone}`}><Icon name="phone" />{fmtPhone(l.seller.phone)}</a> : <span className="dim">Номер не указан</span>) },
  { label: "Экологическая чистота", get: (l) => (l.env_level ? LEVEL_RANK[l.env_level] : null), show: (l) => <EnvPill level={l.env_level} />, better: "high" },
  { label: "Трафик (оценка по дорогам)", get: (l) => (l.traffic_level ? LEVEL_RANK[l.traffic_level] : null), show: (l) => <TrafficPill level={l.traffic_level} />, better: "low" },
  { label: "Инфраструктура ≤ 1 км", get: (l) => l.infra_score, show: (l) => (l.infra_score != null ? `${l.infra_score} из 7 категорий` : "—"), better: "high" },
  ...INFRA.map<Row>(([k, label]) => ({ label: `${label} — ближайший`, get: dist(k), show: (l) => (l.infra?.[k] ? `${fmtDist(l.infra[k].distance_m)}${l.infra[k].name ? ` · ${l.infra[k].name}` : ""}` : "—"), better: "low" })),
];

function best(row: Row, items: Detail[]): Set<number> {
  if (!row.better || items.length < 2) return new Set();
  const vals = items.map((l) => row.get(l)).map((v) => (typeof v === "number" ? v : null));
  const nums = vals.filter((v): v is number => v != null);
  if (nums.length < 2) return new Set();
  const target = row.better === "low" ? Math.min(...nums) : Math.max(...nums);
  if (nums.every((n) => n === target)) return new Set();
  return new Set(items.filter((_, i) => vals[i] === target).map((l) => l.id));
}

export default function Compare() {
  const { ids, remove, clear } = useCompare();
  const d = useApi((s) => api.compare(ids, s), ids.length ? `cmp:${ids.join(",")}` : null);
  const items = (d.data ?? []).filter((l) => ids.includes(l.id));

  return (
    <div className="wrap" style={{ paddingTop: 28 }}>
      <div className="breadcrumb"><Link to="/">Главная</Link><Icon name="chev" /><b>Сравнение</b></div>
      <div className="between wrapflex gap-16 mt-12">
        <div><h1 className="h1">Сравнение объектов</h1><p className="p mt-8">До {MAX_COMPARE} объектов · лучшие значения подсвечены. Добавляйте объекты значком весов в карточках.</p></div>
        {ids.length > 0 && <button className="btn btn--ghost btn--sm" onClick={clear}>Очистить</button>}
      </div>
      <div className="mt-24">
        {ids.length === 0 ? (
          <EmptyState title="Нечего сравнивать" text="Нажмите на значок весов в карточке объекта, чтобы добавить его сюда."><Link className="btn btn--primary btn--sm" to="/search">Перейти к поиску</Link></EmptyState>
        ) : d.error ? <ErrorState message={d.error} onRetry={d.reload} />
        : d.loading && !d.data ? <CardsSkeleton n={Math.min(ids.length, 3)} />
        : (
          <div className="cmp-wrap">
            <table className="cmp">
              <thead>
                <tr>
                  <th className="rowlabel" />
                  {items.map((l) => (
                    <th key={l.id}>
                      <div className="cmp-head">
                        <div className="photo">
                          <button className="fav" aria-label="Убрать из сравнения" onClick={() => remove(l.id)}><Icon name="x" /></button>
                          {l.image ? <img src={l.image} alt={l.title} referrerPolicy="no-referrer" loading="lazy" /> : <div className="ph-empty">Нет фото</div>}
                        </div>
                        <div style={{ padding: "12px 18px" }}><Link to={`/property/${l.id}`} className="title" style={{ fontWeight: 600 }}>{l.title}</Link>
                          <div className="xs">{l.address ?? l.city}</div></div>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {ROWS.map((row) => {
                  const win = best(row, items);
                  return (
                    <tr key={row.label}>
                      <td className="rowlabel">{row.label}</td>
                      {items.map((l) => {
                        const v = row.get(l);
                        return <td key={l.id} className={win.has(l.id) ? "best" : ""}><span className={win.has(l.id) ? "bestv" : ""}>{row.show ? row.show(l) : v ?? "—"}</span></td>;
                      })}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
      <p className="xs mt-16">Расстояния до объектов инфраструктуры — по прямой, данные OpenStreetMap; «—» означает, что данных нет (а не что объекта нет рядом).</p>
    </div>
  );
}
