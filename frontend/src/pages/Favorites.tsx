import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Icon } from "../components/Icon";
import { ListingCard } from "../components/ListingCard";
import { CardsSkeleton, EmptyState, ErrorState } from "../components/States";
import { useAuth } from "../hooks/useAuth";
import { useCompare } from "../hooks/useCompare";
import type { Card } from "../types/api";
import { plural } from "../utils/format";
import { TX_LABEL, TYPE_LABEL } from "../utils/labels";

export default function Favorites() {
  const { user, favorites, savedCards } = useAuth();
  const { ids, toggle, full } = useCompare();
  const [cards, setCards] = useState<Card[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [type, setType] = useState("");
  const [tx, setTx] = useState("");
  const [q, setQ] = useState("");
  const [tick, setTick] = useState(0);

  useEffect(() => {
    setError(null);
    savedCards().then(setCards, (e: Error) => setError(e.message));
    // reload when the account changes or the user presses "retry"; removals are handled locally below
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id, tick]);

  const shown = useMemo(() => (cards ?? []).filter((c) => favorites.has(c.id)
    && (!type || c.property_type === type) && (!tx || c.tx === tx)
    && (!q || `${c.title} ${c.address ?? ""} ${c.city ?? ""}`.toLowerCase().includes(q.toLowerCase()))), [cards, favorites, type, tx, q]);
  const cmpCandidates = shown.filter((c) => ids.includes(c.id)).length;

  return (
    <div className="wrap" style={{ paddingTop: 28 }}>
      <div className="breadcrumb"><Link to="/">Главная</Link><Icon name="chev" /><b>Избранное</b></div>
      <div className="between wrapflex gap-16 mt-12">
        <div><h1 className="h1">Избранное</h1>
          <p className="p mt-8">{favorites.size} {plural(favorites.size, ["объект", "объекта", "объектов"])} · {user ? `аккаунт ${user.email}` : "сохранено в этом браузере"}</p></div>
        {ids.length > 0 && <Link className="btn btn--primary" to="/compare"><Icon name="scale" />Сравнить выбранные ({ids.length})</Link>}
      </div>

      {!user && (
        <div className="note mt-16"><Icon name="info" /><span>Вы не вошли в аккаунт, поэтому избранное хранится только в этом браузере. <Link to="/auth" className="link-arrow" style={{ fontSize: 13 }}>Войдите или зарегистрируйтесь</Link> — сохранённое перенесётся в аккаунт и будет доступно на других устройствах.</span></div>
      )}

      {favorites.size > 0 && (
        <div className="toolbar mt-16">
          <input className="input input--sm" style={{ maxWidth: 260 }} placeholder="Найти среди сохранённых" aria-label="Поиск по избранному" value={q} onChange={(e) => setQ(e.target.value)} />
          <select className="select select--sm" style={{ width: "auto" }} aria-label="Тип" value={type} onChange={(e) => setType(e.target.value)}>
            <option value="">Все типы</option>{Object.entries(TYPE_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
          <select className="select select--sm" style={{ width: "auto" }} aria-label="Сделка" value={tx} onChange={(e) => setTx(e.target.value)}>
            <option value="">Любая сделка</option>{Object.entries(TX_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
          <span className="xs" style={{ marginLeft: "auto" }}>Выбрано для сравнения: {cmpCandidates}</span>
        </div>
      )}

      <div className="mt-24">
        {error ? <ErrorState message={error} onRetry={() => setTick((t) => t + 1)} />
          : favorites.size === 0 ? <EmptyState title="Пока ничего не сохранено" text="Нажмите на сердечко в карточке объекта — он появится здесь."><Link className="btn btn--primary btn--sm" to="/search">Перейти к поиску</Link></EmptyState>
          : cards === null ? <CardsSkeleton n={3} />
          : shown.length === 0 ? <EmptyState title="Нет совпадений" text="Измените условия фильтра избранного." />
          : (
            <div className="cards cards--3">
              {shown.map((c) => (
                <div key={c.id} style={{ display: "grid", gap: 8 }}>
                  <ListingCard item={c} />
                  <button className={`btn btn--sm ${ids.includes(c.id) ? "btn--primary" : "btn--ghost"}`} disabled={!ids.includes(c.id) && full} onClick={() => toggle(c.id)}>
                    <Icon name="scale" />{ids.includes(c.id) ? "Убрать из сравнения" : full ? "Максимум 4 в сравнении" : "Добавить к сравнению"}
                  </button>
                </div>
              ))}
            </div>
          )}
      </div>
    </div>
  );
}
