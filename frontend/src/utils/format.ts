const nf = new Intl.NumberFormat("ru-RU");
const nf1 = new Intl.NumberFormat("ru-RU", { maximumFractionDigits: 1 });

export const fmtNum = (n: number) => nf.format(n);
export const fmtDec = (n: number) => nf1.format(n);

export function fmtPrice(price: number | null, currency = "KZT"): string {
  if (price == null) return "Цена не указана";
  return currency === "USD" ? `$ ${nf.format(price)}` : `${nf.format(price)} ₸`;
}

export function fmtShortPrice(price: number | null, currency = "KZT"): string {
  if (price == null) return "—";
  const sym = currency === "USD" ? "$" : "₸";
  if (price >= 1_000_000) return `${nf1.format(price / 1_000_000)} млн ${sym}`;
  if (price >= 1_000) return `${nf.format(Math.round(price / 1_000))} тыс ${sym}`;
  return `${price} ${sym}`;
}

export const priceSuffix = (tx: string) => (tx === "rent_long" ? " / мес" : tx === "rent_short" ? " / сутки" : "");

export function fmtPhone(p: string): string {
  const m = /^\+7(\d{3})(\d{3})(\d{2})(\d{2})$/.exec(p);
  return m ? `+7 ${m[1]} ${m[2]} ${m[3]} ${m[4]}` : p;
}

export const fmtDist = (m: number) => (m >= 1000 ? `${(m / 1000).toFixed(1).replace(".", ",")} км` : `${Math.round(m)} м`);
export const fmtArea = (n: number | null) => (n == null ? "—" : `${nf1.format(n)} м²`);

export function fmtDate(iso: string | null | undefined, withTime = true): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "—";
  return d.toLocaleString("ru-RU", {
    day: "2-digit", month: "2-digit", year: "numeric",
    ...(withTime ? { hour: "2-digit", minute: "2-digit" } : {}),
  });
}

export function timeAgo(iso: string | null | undefined): string {
  if (!iso) return "—";
  const min = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (min < 1) return "только что";
  if (min < 60) return `${min} мин назад`;
  if (min < 1440) return `${Math.round(min / 60)} ч назад`;
  return `${Math.round(min / 1440)} дн назад`;
}

export function plural(n: number, forms: [string, string, string]): string {
  const a = Math.abs(n) % 100, b = a % 10;
  return a > 10 && a < 20 ? forms[2] : b > 1 && b < 5 ? forms[1] : b === 1 ? forms[0] : forms[2];
}

export const roomsLabel = (r: number | null) => (r == null ? "—" : r === 0 ? "Студия" : `${r}`);
