import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { Gallery } from "../components/Gallery";
import { Icon } from "../components/Icon";
import { EnvPill, FreshnessBadge, InfraScore, SourceBadge, TrafficPill } from "../components/Badges";
import { ListingCard } from "../components/ListingCard";
import { SurroundingsSection } from "../components/SurroundingsSection";
import { EnvSection, TrafficSection } from "../components/EnvTrafficSections";
import { CardsSkeleton, ErrorState } from "../components/States";
import type { TrafficState } from "../components/YandexMap";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { useCompare } from "../hooks/useCompare";
import { api } from "../services/api";
import type { Detail } from "../types/api";
import { fmtArea, fmtDate, fmtDec, fmtNum, fmtPhone, fmtPrice, priceSuffix, roomsLabel } from "../utils/format";
import { BATH_LABEL, MATERIAL_LABEL, SELLER_LABEL, TX_LABEL, TYPE_LABEL } from "../utils/labels";

const yn = (v: boolean | null) => (v == null ? null : v ? "Есть" : "Нет");

function specRows(l: Detail): [string, string | null][] {
  const x = l.extra ?? {};
  const complex = typeof x.complex === "string" ? x.complex : null;
  const ceil = typeof x.ceilingHeight === "number" ? `${x.ceilingHeight} м` : null;
  return [
    ["Тип", TYPE_LABEL[l.property_type] ?? l.property_type],
    ["Комнат", l.rooms != null ? roomsLabel(l.rooms) : null],
    ["Общая площадь", l.area_total ? fmtArea(l.area_total) : null],
    ["Жилая площадь", l.area_living ? fmtArea(l.area_living) : null],
    ["Площадь кухни", l.area_kitchen ? fmtArea(l.area_kitchen) : null],
    ["Участок", l.area_land ? fmtDec(l.area_land) : null],
    ["Этаж", l.floor != null ? `${l.floor}${l.floors_total ? ` из ${l.floors_total}` : ""}` : l.floors_total ? `этажей: ${l.floors_total}` : null],
    ["Год постройки", l.build_year ? String(l.build_year) : null],
    ["Материал дома", l.material ? MATERIAL_LABEL[l.material] ?? l.material : null],
    ["Состояние", l.condition],
    ["Санузел", l.bathroom ? BATH_LABEL[l.bathroom] ?? l.bathroom : null],
    ["Высота потолков", ceil],
    ["Балкон / лоджия", yn(l.balcony)],
    ["Мебель", yn(l.furniture)],
    ["Парковка", yn(l.parking)],
    ["Лифт", yn(l.elevator)],
    ["Жилой комплекс", complex],
  ];
}

function SellerCard({ l }: { l: Detail }) {
  const s = l.seller;
  return (
    <aside className="card seller-card" style={{ padding: 22 }} aria-label="Продавец">
      <div className="label">Продавец</div>
      <div className="row gap-12 mt-12">
        <span className="infra-ico" style={{ width: 44, height: 44, borderRadius: "50%" }}><Icon name="user" /></span>
        <div><b className="h4" style={{ fontSize: 17 }}>{s.name ?? "Имя не указано"}</b>
          <div className="xs">{s.type ? SELLER_LABEL[s.type] ?? s.type : "Тип продавца не указан"}</div></div>
      </div>
      <div className="mt-16">
        {s.phone ? (
          <a className="phone-big" href={`tel:${s.phone}`}><Icon name="phone" />{fmtPhone(s.phone)}</a>
        ) : (
          <>
            <div className="phone-big" style={{ color: "var(--muted-2)", fontSize: 18 }}><Icon name="phone" />Номер не указан</div>
            {s.phone_policy === "hidden_by_source" && (
              <p className="xs mt-8">Источник ({l.source.label}) показывает номер только по кнопке «Показать номер». Qonys не обходит это ограничение и не публикует скрытые номера.</p>
            )}
          </>
        )}
      </div>
      <div className="mt-16">
        <div className="kv"><span className="k">Тип</span><span className="v">{s.type ? SELLER_LABEL[s.type] ?? s.type : "—"}</span></div>
        <div className="kv"><span className="k">Агентство</span><span className="v">{s.agency ?? "—"}</span></div>
        <div className="kv"><span className="k">E-mail</span><span className="v">{s.email ? <a href={`mailto:${s.email}`}>{s.email}</a> : "Не указан"}</span></div>
      </div>
      <hr style={{ border: 0, borderTop: "1px solid var(--line)", margin: "16px 0" }} />
      <div className="label">Данные</div>
      <div className="mt-8">
        <div className="kv"><span className="k">Источник</span><span className="v"><SourceBadge source={l.source} plain /></span></div>
        <div className="kv"><span className="k">ID у источника</span><span className="v num">{l.source.listing_id}</span></div>
        <div className="kv"><span className="k">Опубликовано</span><span className="v">{fmtDate(l.freshness.published_at, false)}</span></div>
        <div className="kv"><span className="k">Обновлено источником</span><span className="v">{fmtDate(l.freshness.source_updated_at)}</span></div>
        <div className="kv"><span className="k">Проверено Qonys</span><span className="v"><FreshnessBadge f={l.freshness} /> <span className="xs">{fmtDate(l.freshness.last_verified_at)}</span></span></div>
        <div className="kv"><span className="k">Координаты</span><span className="v">{{ exact: "точные", building: "дом", street: "улица", approximate: "приблизительно", none: "нет" }[l.geo_precision] ?? l.geo_precision}{l.geo_source ? ` · ${l.geo_source === "source" ? "источник" : l.geo_source}` : ""}</span></div>
      </div>
    </aside>
  );
}

export default function Property() {
  const { id = "" } = useParams();
  const d = useApi((s) => api.listing(id, s), `d:${id}`);
  const sim = useApi((s) => api.similar(id, s), `sim:${id}`);
  const { ids, toggle, full } = useCompare();
  const { favorites, toggleFavorite } = useAuth();
  const [trafficOn, setTrafficOn] = useState(false);
  const [live, setLive] = useState<TrafficState | null>(null);
  const [copied, setCopied] = useState(false);

  if (d.error) return <div className="wrap sec-sm"><ErrorState message={d.error} onRetry={d.reload} /><Link className="link-arrow mt-16" to="/search"><Icon name="arrowL" />К поиску</Link></div>;
  if (!d.data) return <div className="wrap sec-sm"><div className="skeleton" style={{ height: 460 }} /><div className="mt-16"><CardsSkeleton n={3} /></div></div>;
  const l = d.data;
  const removed = l.freshness.status === "removed";
  const rows = specRows(l);
  const missing = rows.filter(([, v]) => v == null).map(([k]) => k.toLowerCase());
  const saved = favorites.has(l.id), inCmp = ids.includes(l.id);

  return (
    <div className="wrap" style={{ paddingTop: 24 }}>
      <div className="breadcrumb">
        <Link to="/">Главная</Link><Icon name="chev" />
        <Link to={`/search?tx=${l.tx}`}>{TX_LABEL[l.tx]}</Link><Icon name="chev" />
        {l.city && <><Link to={`/search?city=${encodeURIComponent(l.city)}`}>{l.city}</Link><Icon name="chev" /></>}
        <b>{l.title}</b>
      </div>

      {removed && <div className="note note--err mt-16"><Icon name="alert" /><span><b>Объявление снято с публикации.</b> Источник больше не подтверждает его — карточка оставлена только для справки.</span></div>}
      {l.freshness.state === "outdated" && <div className="note note--warn mt-16"><Icon name="alert" /><span>Информация могла устареть: объявление давно не перепроверялось. Последняя проверка — {fmtDate(l.freshness.last_verified_at)}.</span></div>}
      {l.freshness.state === "source_unavailable" && <div className="note note--warn mt-16"><Icon name="alert" /><span><b>Источник ({l.source.label}) временно недоступен.</b> Актуальность объявления сейчас подтвердить нельзя; последняя успешная проверка — {fmtDate(l.freshness.last_verified_at)}.</span></div>}

      <div className="between wrapflex gap-16 mt-16">
        <div style={{ minWidth: 0 }}>
          <div className="row gap-12 wrapflex"><SourceBadge source={l.source} />
            <span className="xs">Опубликовано {fmtDate(l.freshness.published_at, false)} · обновлено {fmtDate(l.freshness.source_updated_at)}</span></div>
          <h1 className="h1 mt-8">{l.title}</h1>
          <p className="p row gap-8 mt-8"><Icon name="pin" className="" />{l.address ?? l.city}{l.district ? ` · ${l.district}` : ""}</p>
        </div>
        <div className="row gap-8 wrapflex">
          <button className="btn btn--ghost btn--sm" aria-pressed={saved} onClick={() => toggleFavorite(l.id).catch(() => undefined)}><Icon name="heart" />{saved ? "В избранном" : "В избранное"}</button>
          <button className={`btn btn--ghost btn--sm${inCmp ? " is-on" : ""}`} aria-pressed={inCmp} disabled={!inCmp && full} onClick={() => toggle(l.id)}><Icon name="scale" />{inCmp ? "В сравнении" : "Сравнить"}</button>
          <button className="btn btn--ghost btn--sm" onClick={() => navigator.clipboard?.writeText(location.href).then(() => { setCopied(true); setTimeout(() => setCopied(false), 1800); })}><Icon name="share" />{copied ? "Ссылка скопирована" : "Поделиться"}</button>
        </div>
      </div>

      <div className="mt-16"><Gallery images={l.images} alt={l.title} /></div>

      <div className="detail-grid mt-24">
        <div style={{ minWidth: 0 }}>
          <section className="card" style={{ padding: 24 }}>
            <div className="between wrapflex gap-16">
              <div><div className="h2 num">{fmtPrice(l.price, l.currency)}<span className="h4 dim">{priceSuffix(l.tx)}</span></div>
                <div className="sm mt-8">{l.price_per_m2 && l.tx === "sale" ? `${fmtNum(l.price_per_m2)} ₸ за м² · ` : ""}{l.currency !== "KZT" && l.price_kzt ? `≈ ${fmtNum(l.price_kzt)} ₸ по курсу НБ РК` : "цена указана источником"}</div></div>
              <div className="card-status"><EnvPill level={l.env_level} /><TrafficPill level={l.traffic_level} /><InfraScore score={l.infra_score} /></div>
            </div>
            <div className="metric-row mt-16">
              {l.rooms != null && <div className="stat"><b>{roomsLabel(l.rooms)}</b><span>комнат</span></div>}
              {l.area_total && <div className="stat"><b>{fmtDec(l.area_total)}</b><span>м² общая</span></div>}
              {l.floor != null && <div className="stat"><b>{l.floor}{l.floors_total ? `/${l.floors_total}` : ""}</b><span>этаж</span></div>}
              {l.build_year && <div className="stat"><b>{l.build_year}</b><span>год постройки</span></div>}
            </div>
            <div className="note mt-16"><Icon name="info" /><span>Информация показана так, как её опубликовал источник <b>{l.source.label}</b> (ID {l.source.listing_id}). Цена, контакты и статус могли измениться — уточняйте у продавца.</span></div>
          </section>

          {l.description && (
            <section className="detail-sec"><h2 className="h3">Описание</h2><p className="p-ink mt-12" style={{ whiteSpace: "pre-line" }}>{l.description}</p>
              <p className="xs mt-12">Текст продавца, источник: {l.source.label}.</p></section>
          )}

          <section className="detail-sec">
            <h2 className="h3">Характеристики</h2>
            <div className="char-grid mt-12">
              {rows.filter(([, v]) => v != null).map(([k, v]) => <div className="kv" key={k}><span className="k">{k}</span><span className="v">{v}</span></div>)}
            </div>
            {!!missing.length && <p className="xs mt-12">Источник не указал: {missing.join(", ")}.</p>}
          </section>

          <SurroundingsSection l={l} trafficOn={trafficOn} setTrafficOn={setTrafficOn} onTraffic={setLive} />
          <TrafficSection l={l} live={live} trafficOn={trafficOn} setTrafficOn={setTrafficOn} />
          <EnvSection l={l} />
        </div>
        <SellerCard l={l} />
      </div>

      <section className="sec-sm">
        <h2 className="h2">Похожие объекты</h2>
        <div className="mt-24">
          {sim.loading ? <CardsSkeleton n={3} /> : sim.data?.length ? <div className="cards cards--3">{sim.data.map((c) => <ListingCard key={c.id} item={c} compact />)}</div>
            : <p className="p">Похожих объявлений пока нет.</p>}
        </div>
      </section>
    </div>
  );
}
