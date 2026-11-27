import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { useCompare } from "../hooks/useCompare";
import type { Card } from "../types/api";
import { fmtNum, fmtPrice, priceSuffix, roomsLabel, fmtDist } from "../utils/format";
import { EnvPill, InfraScore, SourceBadge, TrafficPill } from "./Badges";
import { Icon } from "./Icon";
import { SellerStrip } from "./SellerStrip";

export function FavoriteButton({ id }: { id: number }) {
  const { favorites, toggleFavorite } = useAuth();
  const on = favorites.has(id);
  return (
    <button className={`fav${on ? " on" : ""}`} aria-pressed={on} aria-label={on ? "Убрать из избранного" : "Сохранить"}
      title={on ? "Убрать из избранного" : "Сохранить"}
      onClick={(e) => { e.preventDefault(); e.stopPropagation(); toggleFavorite(id).catch(() => undefined); }}>
      <Icon name="heart" />
    </button>
  );
}

export function CompareButton({ id }: { id: number }) {
  const { ids, toggle, full } = useCompare();
  const on = ids.includes(id);
  return (
    <button className={`cmp-btn${on ? " on" : ""}`} aria-pressed={on} disabled={!on && full}
      aria-label={on ? "Убрать из сравнения" : "Добавить к сравнению"}
      title={on ? "Убрать из сравнения" : full ? "Максимум 4 объекта" : "Сравнить"}
      onClick={(e) => { e.preventDefault(); e.stopPropagation(); toggle(id); }}>
      <Icon name="scale" />
    </button>
  );
}

export function ListingCard({ item, compact = false }: { item: Card; compact?: boolean }) {
  const [imgOk, setImgOk] = useState(true);
  const to = `/property/${item.id}`;
  const removed = item.freshness.status === "removed";
  return (
    <article className="pcard">
      <div className="photo">
        <FavoriteButton id={item.id} />
        <CompareButton id={item.id} />
        <Link to={to} tabIndex={-1} aria-hidden="true" style={{ display: "block", height: "100%" }}>
          {item.image && imgOk ? (
            <img src={item.image} alt={item.title} loading="lazy" decoding="async" onError={() => setImgOk(false)} />
          ) : (
            <div className="ph-empty">Нет фото</div>
          )}
        </Link>
        {removed && <span className="pill pill--low" style={{ position: "absolute", left: 10, top: 10 }}>Снято с публикации</span>}
      </div>
      <SellerStrip seller={item.seller} />
      <div className="body">
        <div className="price-row">
          <span className="amount num">{fmtPrice(item.price, item.currency)}{priceSuffix(item.tx)}</span>
          {item.price_per_m2 && item.tx === "sale" && <span className="per xs num">{fmtNum(item.price_per_m2)} ₸/м²</span>}
          <InfraScore score={item.infra_score} />
        </div>
        <div>
          <Link to={to} className="title">{item.title}</Link>
          <div className="addr"><Icon name="pin" /><span>{item.address ?? item.city ?? "Адрес не указан"}{item.district && !item.address?.includes(item.district) ? `, ${item.district}` : ""}</span></div>
        </div>
        <div className="specs">
          {item.rooms != null && <span><Icon name="home" />{roomsLabel(item.rooms)} {item.rooms === 0 ? "" : "комн."}</span>}
          {item.area_total && <span><Icon name="area" />{item.area_total} м²</span>}
          {item.floor != null && <span><Icon name="layers" />{item.floor}{item.floors_total ? `/${item.floors_total}` : ""} эт.</span>}
        </div>
        {!compact && item.infra_chips.length > 0 && (
          <div className="why">
            {item.infra_chips.map((c) => <span className="tag" key={c.key}><Icon name="check" />{c.label} {fmtDist(c.distance_m)}</span>)}
          </div>
        )}
        <div className="card-status"><EnvPill level={item.env_level} /><TrafficPill level={item.traffic_level} /></div>
        <div className="card-source">
          <SourceBadge source={item.source} />
          {item.freshness.stale && (
            <span className="card-stale" title="Источник давно не подтверждал объявление или сейчас недоступен — данные могут быть неактуальны.">
              <Icon name="alert" />может быть устарело
            </span>
          )}
        </div>
      </div>
    </article>
  );
}
