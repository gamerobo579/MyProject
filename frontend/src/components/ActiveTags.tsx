import type { Filters, FilterKey } from "../types/filters";
import { fmtNum } from "../utils/format";
import { BATH_LABEL, ENV_WORD, MATERIAL_LABEL, SELLER_LABEL, TX_LABEL, TYPE_LABEL } from "../utils/labels";
import { Icon } from "./Icon";

interface Tag { id: string; label: string; clear: Partial<Record<FilterKey, undefined> | Filters> }

const cur = (f: Filters) => (f.currency === "USD" ? "$" : "₸");
const rng = (lo: number | undefined, hi: number | undefined, unit: string) =>
  lo != null && hi != null ? `${fmtNum(lo)}–${fmtNum(hi)} ${unit}` : lo != null ? `от ${fmtNum(lo)} ${unit}` : `до ${fmtNum(hi!)} ${unit}`;

/** Human-readable chips for every applied filter; each knows which keys to clear. */
export function activeTags(f: Filters, sourceLabels: Record<string, string> = {}): Tag[] {
  const t: Tag[] = [];
  const add = (id: string, label: string, ...keys: FilterKey[]) => t.push({ id, label, clear: Object.fromEntries(keys.map((k) => [k, undefined])) });
  if (f.q) add("q", `«${f.q}»`, "q");
  f.tx?.forEach((v) => t.push({ id: `tx${v}`, label: TX_LABEL[v] ?? v, clear: { tx: f.tx!.filter((x) => x !== v) } }));
  f.type?.forEach((v) => t.push({ id: `type${v}`, label: TYPE_LABEL[v] ?? v, clear: { type: f.type!.filter((x) => x !== v) } }));
  if (f.price_min != null || f.price_max != null) add("price", `Цена ${rng(f.price_min, f.price_max, cur(f))}`, "price_min", "price_max");
  if (f.ppm_min != null || f.ppm_max != null) add("ppm", `За м² ${rng(f.ppm_min, f.ppm_max, "₸")}`, "ppm_min", "ppm_max");
  if (f.city) add("city", f.city, "city", "district");
  if (f.district) add("district", f.district, "district");
  if (f.neighborhood) add("nb", `Мкр: ${f.neighborhood}`, "neighborhood");
  if (f.street) add("street", `Улица: ${f.street}`, "street");
  if (f.bbox) add("bbox", "Область карты", "bbox");
  if (f.rooms?.length) add("rooms", `Комнат: ${f.rooms.map((r) => (r === 5 ? "5+" : r)).join(", ")}`, "rooms");
  if (f.area_min != null || f.area_max != null) add("area", `Площадь ${rng(f.area_min, f.area_max, "м²")}`, "area_min", "area_max");
  if (f.kitchen_min != null || f.kitchen_max != null) add("kitchen", `Кухня ${rng(f.kitchen_min, f.kitchen_max, "м²")}`, "kitchen_min", "kitchen_max");
  if (f.floor_min != null || f.floor_max != null) add("floor", `Этаж ${rng(f.floor_min, f.floor_max, "")}`.trim(), "floor_min", "floor_max");
  if (f.not_first) add("nf", "Не первый этаж", "not_first");
  if (f.not_last) add("nl", "Не последний этаж", "not_last");
  if (f.floors_min != null || f.floors_max != null) add("floors", `Этажность ${rng(f.floors_min, f.floors_max, "")}`.trim(), "floors_min", "floors_max");
  if (f.year_min != null || f.year_max != null) add("year", `Год ${f.year_min ?? ""}–${f.year_max ?? ""}`, "year_min", "year_max");
  f.material?.forEach((v) => t.push({ id: `m${v}`, label: MATERIAL_LABEL[v] ?? v, clear: { material: f.material!.filter((x) => x !== v) } }));
  f.condition?.forEach((v) => t.push({ id: `c${v}`, label: v, clear: { condition: f.condition!.filter((x) => x !== v) } }));
  f.bathroom?.forEach((v) => t.push({ id: `b${v}`, label: `Санузел: ${BATH_LABEL[v]?.toLowerCase() ?? v}`, clear: { bathroom: f.bathroom!.filter((x) => x !== v) } }));
  if (f.balcony) add("balcony", "Балкон", "balcony");
  if (f.furniture) add("furniture", "Мебель", "furniture");
  if (f.parking) add("parking", "Парковка", "parking");
  if (f.elevator) add("elevator", "Лифт", "elevator");
  f.seller?.forEach((v) => t.push({ id: `s${v}`, label: SELLER_LABEL[v] ?? v, clear: { seller: f.seller!.filter((x) => x !== v) } }));
  f.env?.forEach((v) => t.push({ id: `e${v}`, label: `Экология: ${v === "na" ? "нет данных" : ENV_WORD[v as "low"]}`, clear: { env: f.env!.filter((x) => x !== v) } }));
  f.traffic?.forEach((v) => t.push({ id: `t${v}`, label: `Трафик: ${v === "na" ? "нет данных" : ENV_WORD[v as "low"]}`, clear: { traffic: f.traffic!.filter((x) => x !== v) } }));
  f.source?.forEach((v) => t.push({ id: `src${v}`, label: sourceLabels[v] ?? v, clear: { source: f.source!.filter((x) => x !== v) } }));
  return t;
}

export function ActiveTags({ filters, sourceLabels, onChange, onReset }: { filters: Filters; sourceLabels?: Record<string, string>; onChange: (f: Filters) => void; onReset: () => void }) {
  const tags = activeTags(filters, sourceLabels);
  if (!tags.length) return null;
  return (
    <div className="chipset" aria-label="Активные фильтры">
      {tags.map((tg) => (
        <button key={tg.id} className="chip chip--on" onClick={() => onChange({ ...filters, ...tg.clear } as Filters)} title="Убрать фильтр">
          {tg.label}<span className="x"><Icon name="x" /></span>
        </button>
      ))}
      {tags.length > 1 && <button className="btn btn--quiet btn--sm" onClick={onReset}>Сбросить всё</button>}
    </div>
  );
}
