import { useEffect, useState, type ReactNode } from "react";
import type { Facets, SourceInfo } from "../types/api";
import { cleanFilters, countActive, type Filters } from "../types/filters";
import { fmtNum } from "../utils/format";
import { BATH_LABEL, MATERIAL_LABEL, SELLER_LABEL, TX_LABEL, TYPE_LABEL } from "../utils/labels";
import { Icon } from "./Icon";

/* ---------- small controls ---------- */
function Acc({ id, title, summary, open, onToggle, children }: { id: string; title: string; summary?: string; open: boolean; onToggle: (id: string) => void; children: ReactNode }) {
  return (
    <div className={`acc${open ? " is-open" : ""}`}>
      <button className="acc-h" aria-expanded={open} onClick={() => onToggle(id)}>
        <span>{title}</span>{summary && <span className="sum">{summary}</span>}<Icon name="chev" />
      </button>
      <div className="acc-b">{children}</div>
    </div>
  );
}

function Checks({ options, value, onChange }: { options: { value: string; label: string; count?: number }[]; value: string[] | undefined; onChange: (v: string[] | undefined) => void }) {
  const sel = value ?? [];
  const flip = (v: string) => {
    const next = sel.includes(v) ? sel.filter((x) => x !== v) : [...sel, v];
    onChange(next.length ? next : undefined);
  };
  return (
    <div>
      {options.map((o) => (
        <label className="check" key={o.value}>
          <input type="checkbox" checked={sel.includes(o.value)} onChange={() => flip(o.value)} />
          <span className="box"><Icon name="check" /></span>{o.label}
          {o.count != null && <span className="count num">{fmtNum(o.count)}</span>}
        </label>
      ))}
    </div>
  );
}

function Num({ value, onChange, placeholder, label }: { value?: number; onChange: (n?: number) => void; placeholder: string; label: string }) {
  return (
    <input className="input input--sm num" type="number" inputMode="decimal" min={0} aria-label={label} placeholder={placeholder}
      value={value ?? ""} onChange={(e) => onChange(e.target.value === "" ? undefined : Number(e.target.value))} />
  );
}

function Range({ label, lo, hi, onLo, onHi, ph = ["от", "до"] }: { label: string; lo?: number; hi?: number; onLo: (n?: number) => void; onHi: (n?: number) => void; ph?: [string, string] }) {
  return (
    <div>
      <div className="sub-label" style={{ marginBottom: 6 }}>{label}</div>
      <div className="two"><Num value={lo} onChange={onLo} placeholder={ph[0]} label={`${label} ${ph[0]}`} /><Num value={hi} onChange={onHi} placeholder={ph[1]} label={`${label} ${ph[1]}`} /></div>
    </div>
  );
}

function Toggle({ label, checked, onChange }: { label: string; checked?: boolean; onChange: (b?: boolean) => void }) {
  return (
    <label className="check">
      <input type="checkbox" checked={!!checked} onChange={(e) => onChange(e.target.checked || undefined)} />
      <span className="box"><Icon name="check" /></span>{label}
    </label>
  );
}

const LEVEL_OPTS = (na: boolean) => [
  { value: "high", label: "Высокий" }, { value: "mid", label: "Средний" }, { value: "low", label: "Низкий" },
  ...(na ? [{ value: "na", label: "Нет данных" }] : []),
];
const TRAFFIC_OPTS = [{ value: "low", label: "Низкий" }, { value: "mid", label: "Средний" }, { value: "high", label: "Высокий" }, { value: "na", label: "Нет данных" }];

/* ---------- panel ---------- */
interface Props {
  value: Filters;
  facets: Facets | null;
  sources: SourceInfo[];
  onApply: (f: Filters) => void;
  onReset: () => void;
  className?: string;
  onClose?: () => void;
}

export function FilterPanel({ value, facets, sources, onApply, onReset, className = "", onClose }: Props) {
  const [d, setD] = useState<Filters>(value);
  const [open, setOpen] = useState<Set<string>>(new Set(["tx", "type", "price", "loc"]));
  useEffect(() => setD(value), [value]);
  const set = <K extends keyof Filters>(k: K, v: Filters[K] | undefined) => setD((p) => ({ ...p, [k]: v }));
  const toggle = (id: string) => setOpen((s) => { const n = new Set(s); n.has(id) ? n.delete(id) : n.add(id); return n; });
  const isOpen = (id: string) => open.has(id);
  const nSel = (a?: unknown[]) => (a?.length ? `${a.length} выбр.` : "");
  const range = (lo?: number, hi?: number) => (lo != null || hi != null ? `${lo ?? ""}–${hi ?? ""}` : "");
  const flags = [d.balcony, d.furniture, d.parking, d.elevator].filter(Boolean).length;
  const districts = (facets?.districts ?? []).filter((x) => !d.city || x.city === d.city);
  const A = (p: Omit<Parameters<typeof Acc>[0], "open" | "onToggle">) => <Acc {...p} open={isOpen(p.id)} onToggle={toggle} />;

  return (
    <aside className={`side ${className}`} aria-label="Фильтры">
      <div className="side-card">
        <div className="between" style={{ padding: "14px 18px", borderBottom: "1px solid var(--line)" }}>
          <b className="h4" style={{ fontSize: 16 }}>Фильтры{countActive(value) ? ` · ${countActive(value)}` : ""}</b>
          {onClose && <button className="icon-btn drawer-close" aria-label="Закрыть" onClick={onClose}><Icon name="x" /></button>}
        </div>

        {A({ id: "tx", title: "Сделка", summary: d.tx?.map((t) => TX_LABEL[t]?.split(" ")[0]).join(", "), children:
          <Checks value={d.tx} onChange={(v) => set("tx", v)}
            options={Object.entries(TX_LABEL).map(([value, label]) => ({ value, label, count: facets?.tx[value] }))} /> })}

        {A({ id: "type", title: "Тип недвижимости", summary: nSel(d.type), children:
          <Checks value={d.type} onChange={(v) => set("type", v)}
            options={Object.entries(TYPE_LABEL).map(([value, label]) => ({ value, label, count: facets?.types[value] ?? 0 }))} /> })}

        {A({ id: "price", title: "Цена", summary: range(d.price_min, d.price_max), children: <>
          <select className="select select--sm" aria-label="Валюта" value={d.currency ?? "KZT"} onChange={(e) => set("currency", e.target.value === "KZT" ? undefined : (e.target.value as "USD"))}>
            <option value="KZT">Тенге ₸</option><option value="USD">Доллары $ (курс НБ РК)</option>
          </select>
          <Range label={`Цена, ${d.currency === "USD" ? "$" : "₸"}`} lo={d.price_min} hi={d.price_max} onLo={(n) => set("price_min", n)} onHi={(n) => set("price_max", n)} />
          <Range label="Цена за м², ₸" lo={d.ppm_min} hi={d.ppm_max} onLo={(n) => set("ppm_min", n)} onHi={(n) => set("ppm_max", n)} />
        </> })}

        {A({ id: "loc", title: "Локация", summary: d.city ?? "", children: <>
          <input className="input input--sm" placeholder="Поиск: адрес, ЖК, слово из описания" aria-label="Поиск" value={d.q ?? ""} onChange={(e) => set("q", e.target.value || undefined)} />
          <select className="select select--sm" aria-label="Город" value={d.city ?? ""} onChange={(e) => setD((p) => ({ ...p, city: e.target.value || undefined, district: undefined }))}>
            <option value="">Все города</option>
            {facets?.cities.map((c) => <option key={c.name} value={c.name}>{c.name} ({c.count})</option>)}
          </select>
          <select className="select select--sm" aria-label="Район" value={d.district ?? ""} onChange={(e) => set("district", e.target.value || undefined)}>
            <option value="">Все районы</option>
            {districts.map((x) => <option key={x.city + x.name} value={x.name}>{x.name} ({x.count})</option>)}
          </select>
          <input className="input input--sm" placeholder="Микрорайон" aria-label="Микрорайон" value={d.neighborhood ?? ""} onChange={(e) => set("neighborhood", e.target.value || undefined)} />
          <input className="input input--sm" placeholder="Улица" aria-label="Улица" value={d.street ?? ""} onChange={(e) => set("street", e.target.value || undefined)} />
          {d.bbox && <div className="row between"><span className="chip chip--teal chip--sm"><Icon name="pin" />Область карты</span><button className="link-arrow" style={{ fontSize: 12 }} onClick={() => set("bbox", undefined)}>Сбросить</button></div>}
        </> })}

        {A({ id: "rooms", title: "Комнаты и площадь", summary: d.rooms?.length ? d.rooms.join(", ") : range(d.area_min, d.area_max), children: <>
          <div className="chipset">
            {[1, 2, 3, 4, 5].map((r) => {
              const on = d.rooms?.includes(r);
              return <button key={r} className={`chip chip--sm${on ? " chip--on" : ""}`} aria-pressed={!!on}
                onClick={() => { const n = on ? d.rooms!.filter((x) => x !== r) : [...(d.rooms ?? []), r]; set("rooms", n.length ? n : undefined); }}>{r === 5 ? "5+" : r}</button>;
            })}
          </div>
          <Range label="Общая площадь, м²" lo={d.area_min} hi={d.area_max} onLo={(n) => set("area_min", n)} onHi={(n) => set("area_max", n)} />
          <Range label="Площадь кухни, м²" lo={d.kitchen_min} hi={d.kitchen_max} onLo={(n) => set("kitchen_min", n)} onHi={(n) => set("kitchen_max", n)} />
        </> })}

        {A({ id: "house", title: "Дом и этаж", summary: range(d.year_min, d.year_max), children: <>
          <Range label="Этаж" lo={d.floor_min} hi={d.floor_max} onLo={(n) => set("floor_min", n)} onHi={(n) => set("floor_max", n)} />
          <Toggle label="Не первый этаж" checked={d.not_first} onChange={(b) => set("not_first", b)} />
          <Toggle label="Не последний этаж" checked={d.not_last} onChange={(b) => set("not_last", b)} />
          <Range label="Этажей в доме" lo={d.floors_min} hi={d.floors_max} onLo={(n) => set("floors_min", n)} onHi={(n) => set("floors_max", n)} />
          <Range label="Год постройки" lo={d.year_min} hi={d.year_max} onLo={(n) => set("year_min", n)} onHi={(n) => set("year_max", n)} />
          <div className="sub-label">Материал дома</div>
          <Checks value={d.material} onChange={(v) => set("material", v)} options={Object.entries(MATERIAL_LABEL).map(([value, label]) => ({ value, label }))} />
          {!!facets?.condition.length && <>
            <div className="sub-label">Состояние</div>
            <Checks value={d.condition} onChange={(v) => set("condition", v)} options={facets.condition.map((c) => ({ value: c, label: c }))} />
          </>}
          <p className="xs">Не все источники сообщают материал и состояние: объявления без значения в такую выборку не попадают.</p>
        </> })}

        {A({ id: "amen", title: "Удобства", summary: flags || d.bathroom?.length ? `${flags + (d.bathroom?.length ?? 0)} выбр.` : "", children: <>
          <div className="sub-label">Санузел</div>
          <Checks value={d.bathroom} onChange={(v) => set("bathroom", v)} options={Object.entries(BATH_LABEL).map(([value, label]) => ({ value, label }))} />
          <Toggle label="Балкон / лоджия" checked={d.balcony} onChange={(b) => set("balcony", b)} />
          <Toggle label="Мебель" checked={d.furniture} onChange={(b) => set("furniture", b)} />
          <Toggle label="Парковка" checked={d.parking} onChange={(b) => set("parking", b)} />
          <Toggle label="Лифт" checked={d.elevator} onChange={(b) => set("elevator", b)} />
          <p className="xs">Показываются только объявления, где источник явно указал эту опцию.</p>
        </> })}

        {A({ id: "seller", title: "Продавец", summary: nSel(d.seller), children:
          <Checks value={d.seller} onChange={(v) => set("seller", v)} options={Object.entries(SELLER_LABEL).map(([value, label]) => ({ value, label }))} /> })}

        {A({ id: "env", title: "Экологическая чистота", summary: nSel(d.env), children: <>
          <Checks value={d.env} onChange={(v) => set("env", v)} options={LEVEL_OPTS(true)} />
          <p className="xs">«Высокий» — чище. Оценка по PM2.5/PM10 (измерения или модель) и промышленным объектам.</p>
        </> })}

        {A({ id: "traffic", title: "Загруженность дорог", summary: nSel(d.traffic), children: <>
          <Checks value={d.traffic} onChange={(v) => set("traffic", v)} options={TRAFFIC_OPTS} />
          <p className="xs">Оценка по классу ближайших дорог (OSM), не онлайн-пробки.</p>
        </> })}

        {!!sources.length && A({ id: "source", title: "Источник", summary: nSel(d.source), children:
          <Checks value={d.source} onChange={(v) => set("source", v)}
            options={sources.filter((s) => s.active_listings > 0 || s.state === "active").map((s) => ({ value: s.key, label: s.label, count: s.active_listings }))} /> })}

        <div className="side-foot">
          <button className="btn btn--primary grow" onClick={() => { onApply(cleanFilters(d)); onClose?.(); }}>Применить</button>
          <button className="btn btn--ghost" onClick={() => { onReset(); onClose?.(); }}>Сбросить</button>
        </div>
      </div>
    </aside>
  );
}
