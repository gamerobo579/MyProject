// Filters live in the URL, so the list, the map and shared links always show the same result set.
export interface Filters {
  q?: string;
  tx?: string[];
  type?: string[];
  price_min?: number;
  price_max?: number;
  currency?: "KZT" | "USD";
  ppm_min?: number;
  ppm_max?: number;
  city?: string;
  district?: string;
  neighborhood?: string;
  street?: string;
  bbox?: string;
  rooms?: number[];
  area_min?: number;
  area_max?: number;
  kitchen_min?: number;
  kitchen_max?: number;
  floor_min?: number;
  floor_max?: number;
  not_first?: boolean;
  not_last?: boolean;
  floors_min?: number;
  floors_max?: number;
  year_min?: number;
  year_max?: number;
  material?: string[];
  condition?: string[];
  bathroom?: string[];
  balcony?: boolean;
  furniture?: boolean;
  parking?: boolean;
  elevator?: boolean;
  seller?: string[];
  env?: string[];
  traffic?: string[];
  source?: string[];
}

export type FilterKey = keyof Filters;
export type Sort = "newest" | "price_asc" | "price_desc" | "area_desc" | "ppm_asc" | "env" | "traffic";

type Kind = "str" | "num" | "bool" | "list" | "numlist";
export const FIELD_KIND: Record<FilterKey, Kind> = {
  q: "str", tx: "list", type: "list", price_min: "num", price_max: "num", currency: "str", ppm_min: "num",
  ppm_max: "num", city: "str", district: "str", neighborhood: "str", street: "str", bbox: "str", rooms: "numlist",
  area_min: "num", area_max: "num", kitchen_min: "num", kitchen_max: "num", floor_min: "num", floor_max: "num",
  not_first: "bool", not_last: "bool", floors_min: "num", floors_max: "num", year_min: "num", year_max: "num",
  material: "list", condition: "list", bathroom: "list", balcony: "bool", furniture: "bool", parking: "bool",
  elevator: "bool", seller: "list", env: "list", traffic: "list", source: "list",
};
const KEYS = Object.keys(FIELD_KIND) as FilterKey[];

export function parseFilters(sp: URLSearchParams): Filters {
  const out: Record<string, unknown> = {};
  for (const k of KEYS) {
    const kind = FIELD_KIND[k];
    if (kind === "list" || kind === "numlist") {
      const vals = sp.getAll(k);
      if (vals.length) out[k] = kind === "numlist" ? vals.map(Number).filter((n) => !Number.isNaN(n)) : vals;
    } else if (sp.has(k)) {
      const v = sp.get(k)!;
      if (kind === "num") {
        const n = Number(v);
        if (v !== "" && !Number.isNaN(n)) out[k] = n;
      } else if (kind === "bool") {
        if (v === "1" || v === "true") out[k] = true;
      } else if (v) out[k] = v;
    }
  }
  return out as Filters;
}

export function filtersToParams(f: Filters, extra: Record<string, string | number | undefined> = {}): URLSearchParams {
  const sp = new URLSearchParams();
  for (const k of KEYS) {
    const v = f[k] as unknown;
    if (v === undefined || v === null || v === "" || v === false) continue;
    if (Array.isArray(v)) v.forEach((x) => sp.append(k, String(x)));
    else sp.set(k, v === true ? "1" : String(v));
  }
  for (const [k, v] of Object.entries(extra)) if (v !== undefined && v !== "") sp.set(k, String(v));
  return sp;
}

/** Remove empty values so equality / "is anything applied" checks are simple. */
export function cleanFilters(f: Filters): Filters {
  return parseFilters(filtersToParams(f));
}

export function countActive(f: Filters): number {
  return KEYS.filter((k) => k !== "currency" && k in f).length;
}
