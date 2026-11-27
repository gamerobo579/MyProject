import { useState } from "react";
import { useNavigate } from "react-router-dom";
import type { Facets } from "../types/api";
import { filtersToParams, type Filters } from "../types/filters";
import { TX_LABEL, TYPE_LABEL } from "../utils/labels";
import { Icon } from "./Icon";

/** Home-page search: builds the same URL filters the search page understands. */
export function SearchBar({ facets, className = "" }: { facets: Facets | null; className?: string }) {
  const nav = useNavigate();
  const [city, setCity] = useState("");
  const [tx, setTx] = useState("sale");
  const [type, setType] = useState("");
  const [rooms, setRooms] = useState("");
  const [price, setPrice] = useState("");
  const [env, setEnv] = useState("");

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    const f: Filters = {
      tx: [tx], city: city || undefined, type: type ? [type] : undefined, rooms: rooms ? [Number(rooms)] : undefined,
      price_max: price ? Number(price) : undefined, env: env ? [env] : undefined,
    };
    nav(`/search?${filtersToParams(f)}`);
  };

  return (
    <form className={`searchbar ${className}`} onSubmit={submit} role="search" aria-label="Поиск недвижимости">
      <label className="cell"><span className="label">Город</span>
        <select value={city} onChange={(e) => setCity(e.target.value)}>
          <option value="">Все города</option>{facets?.cities.map((c) => <option key={c.name}>{c.name}</option>)}
        </select></label>
      <span className="sep" />
      <label className="cell"><span className="label">Сделка</span>
        <select value={tx} onChange={(e) => setTx(e.target.value)}>{Object.entries(TX_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
      <span className="sep" />
      <label className="cell"><span className="label">Тип жилья</span>
        <select value={type} onChange={(e) => setType(e.target.value)}><option value="">Любой</option>{Object.entries(TYPE_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
      <span className="sep" />
      <label className="cell"><span className="label">Комнаты</span>
        <select value={rooms} onChange={(e) => setRooms(e.target.value)}><option value="">Любое</option>{[1, 2, 3, 4].map((n) => <option key={n} value={n}>{n}</option>)}<option value="5">5+</option></select></label>
      <span className="sep" />
      <label className="cell"><span className="label">Цена до, ₸</span>
        <input type="number" min={0} inputMode="numeric" placeholder="Любая" value={price} onChange={(e) => setPrice(e.target.value)} /></label>
      <span className="sep" />
      <label className="cell"><span className="label">Экология</span>
        <select value={env} onChange={(e) => setEnv(e.target.value)}><option value="">Любая</option><option value="high">Высокая</option><option value="mid">Средняя</option><option value="low">Низкая</option></select></label>
      <button className="btn btn--primary btn--lg go" type="submit"><Icon name="search" />Найти жильё</button>
    </form>
  );
}
