import type { Level } from "../types/api";

export const TX_LABEL: Record<string, string> = { sale: "Купить", rent_long: "Аренда (долгосрок)", rent_short: "Аренда (посуточно)" };
export const TYPE_LABEL: Record<string, string> = {
  apartment: "Квартира", house: "Дом", cottage: "Коттедж / дача", townhouse: "Таунхаус", land: "Участок", commercial: "Коммерческая",
};
export const SELLER_LABEL: Record<string, string> = { owner: "Частное лицо", agent: "Риелтор", agency: "Агентство", developer: "Застройщик" };
export const MATERIAL_LABEL: Record<string, string> = { brick: "Кирпичный", panel: "Панельный", monolith: "Монолитный", wood: "Деревянный", block: "Блочный" };
export const BATH_LABEL: Record<string, string> = { separate: "Раздельный", combined: "Совмещённый", multiple: "2 и более" };
export const SORT_LABEL: Record<string, string> = {
  newest: "Сначала новые", price_asc: "Цена ↑", price_desc: "Цена ↓", area_desc: "Площадь ↓", ppm_asc: "Цена за м² ↑",
  env: "Экология", traffic: "Трафик",
};
export const SELLER_SHORT: Record<string, string> = { owner: "Частное лицо", agent: "Риелтор", agency: "Агентство", developer: "Застройщик" };

export const ENV_WORD: Record<Level, string> = { low: "низкий", mid: "средний", high: "высокий" };
export const ENV_CLASS: Record<Level, string> = { low: "pill--low", mid: "pill--mid", high: "pill--hi" };
export const TR_CLASS: Record<Level, string> = { low: "pill--tr-low", mid: "pill--tr-mid", high: "pill--tr-high" };
export const ENV_COLOR: Record<string, string> = { high: "#20A58A", mid: "#B8802A", low: "#B4453C", na: "#7B8798" };

export const ROAD_LABEL: Record<string, string> = { motorway: "магистраль", trunk: "магистраль", primary: "главная улица", secondary: "улица районного значения" };

export const CATEGORY_ICON: Record<string, string> = {
  school: "school", kindergarten: "kinder", hospital: "hospital", pharmacy: "pharmacy", grocery: "cart", mall: "building",
  transit: "bus", park: "tree", university: "doc", food: "star", sports: "target",
};
export const CATEGORY_COLOR: Record<string, string> = {
  school: "#4776A8", kindergarten: "#8B6FB0", hospital: "#B4453C", pharmacy: "#D9534F", grocery: "#20A58A", mall: "#14715F",
  transit: "#6C7A91", park: "#6B9A4E", university: "#2F5FA8", food: "#B8802A", sports: "#E07B39",
};

export const SOURCE_MARK: Record<string, string> = { krisha: "K", korter: "Ko", olx: "OLX", homsters: "H" };
