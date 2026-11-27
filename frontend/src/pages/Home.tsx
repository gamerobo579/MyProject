import { useState } from "react";
import { Link } from "react-router-dom";
import { Icon } from "../components/Icon";
import { ListingCard } from "../components/ListingCard";
import { SearchBar } from "../components/SearchBar";
import { CardsSkeleton, ErrorState } from "../components/States";
import { MapView, MapSwitch } from "../components/MapView";
import { CAN_SWITCH, useMapProvider } from "../services/mapConfig";
import type { TrafficState } from "../types/map";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { filtersToParams } from "../types/filters";
import { fmtDate, fmtNum, plural } from "../utils/format";
import { CATEGORY_ICON } from "../utils/labels";

const CITY_PHOTO: Record<string, string> = { Алматы: "/img/almaty.jpg", Астана: "/img/astana.jpg" };
const CITY_CENTER: Record<string, [number, number]> = { Алматы: [43.2389, 76.9455], Астана: [51.1282, 71.4304] };
const AROUND = [
  ["school", "Школы"], ["kindergarten", "Детские сады"], ["grocery", "Магазины"], ["pharmacy", "Аптеки"],
  ["hospital", "Клиники"], ["transit", "Остановки"], ["park", "Парки"],
];

function TrafficWidget() {
  const { liveTraffic } = useMapProvider();
  const [city, setCity] = useState("Алматы");
  const [t, setT] = useState<TrafficState | null>(null);
  const time = t?.timestamp ? new Date(t.timestamp * 1000).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }) : null;
  const word = t?.level == null ? null : t.level <= 3 ? "Свободно" : t.level <= 6 ? "Местами затруднено" : "Сильные пробки";
  return (
    <div className="card" style={{ padding: 20 }}>
      <div className="between wrapflex gap-12">
        <h3 className="h4">Пробки сейчас · Яндекс Карты</h3>
        {liveTraffic && <div className="chipset">
          {Object.keys(CITY_CENTER).map((c) => <button key={c} className={`chip chip--sm${c === city ? " chip--on" : ""}`} onClick={() => { setT(null); setCity(c); }}>{c}</button>)}
        </div>}
      </div>
      {!liveTraffic && (
        <div className="mt-12">
          <p className="sm">Живые пробки показывает только слой Яндекс Карт, а сейчас выбрана карта OpenStreetMap — без данных о пробках. Мы не подставляем оценку вместо измерения.</p>
          {CAN_SWITCH && <div className="mt-12"><MapSwitch inline /></div>}
        </div>
      )}
      {liveTraffic && <div className="traffic-live mt-12">
        <span className="tl-score num">{t?.level ?? "—"}</span>
        <div><b style={{ color: "var(--navy)" }}>{t?.level != null ? `${t.level} из 10 баллов` : "Загрузка…"}</b>
          <div className="xs">{word ? `${word} · замер Яндекса в ${time}` : "данные приходят из слоя пробок Яндекс Карт"}</div></div>
      </div>}
      {liveTraffic && <MapView key={city} className="mt-12" style={{ height: 300 }} center={CITY_CENTER[city]} zoom={11} points={[]} traffic onTraffic={setT} />}
      {liveTraffic && <p className="xs mt-12">Это живые пробки города — они меняются в течение дня. Оценка «Трафик» в карточках объектов — другая: она структурная (по классу ближайших дорог) и не меняется.</p>}
    </div>
  );
}

export default function Home() {
  const meta = useApi((s) => api.meta(s), "meta");
  const facets = useApi((s) => api.facets(s), "facets");
  const best = useApi((s) => api.listings(filtersToParams({}, { sort: "env", per_page: 3 }), s), "home-best");
  const recent = useApi((s) => api.listings(filtersToParams({}, { sort: "newest", per_page: 6 }), s), "home-recent");
  const m = meta.data, f = facets.data;
  const active = m?.sources.filter((s) => s.state === "active") ?? [];
  const env = f?.env ?? {};

  return (
    <>
      <section className="hero">
        <div className="wrap hero-grid">
          <div>
            <span className="chip chip--teal chip--sm"><Icon name="shield" />{m ? `${fmtNum(m.total_active)} объявлений · ${active.length} ${plural(active.length, ["источник", "источника", "источников"])} · обновлено ${fmtDate(m.last_success_at)}` : "Агрегатор недвижимости Казахстана"}</span>
            <h1 className="display mt-16">Найдите не просто жильё. Найдите <span className="accent">место для жизни.</span></h1>
            <p className="p mt-16" style={{ maxWidth: 520 }}>
              Qonys собирает объявления из открытых источников и показывает то, чего нет в обычных каталогах: телефон продавца в карточке, экологию района, загруженность дорог и инфраструктуру рядом — на карте.
            </p>
            <div className="hero-stats">
              <div className="stat"><b className="num">{m ? fmtNum(m.total_active) : "—"}</b><span>объявлений в базе</span></div>
              <div className="stat"><b className="num">{f ? f.cities.length : "—"}</b><span>{f ? plural(f.cities.length, ["город", "города", "городов"]) : "городов"}</span></div>
              <div className="stat"><b className="num">{active.length || "—"}</b><span>активных {plural(active.length, ["источник", "источника", "источников"])}</span></div>
            </div>
          </div>
          <div className="hero-photo">
            <img src="/img/hero.jpg" alt="Алматы на фоне гор" fetchPriority="high" />
            <div className="hero-float">
              <div className="label" style={{ marginBottom: 8 }}>Экология в нашей базе</div>
              {(["high", "mid", "low", "na"] as const).map((k) => (
                <div key={k} className="between" style={{ padding: "3px 0" }}>
                  <span>{{ high: "Высокий", mid: "Средний", low: "Низкий", na: "Нет данных" }[k]}</span><b className="num">{fmtNum(env[k] ?? 0)}</b>
                </div>
              ))}
              <p className="xs mt-8">Число объявлений по уровню экологической чистоты района.</p>
            </div>
          </div>
        </div>
        <div className="wrap" style={{ paddingBottom: 12 }}><SearchBar facets={f} /></div>
      </section>

      <section className="wrap sources-strip" aria-label="Источники">
        <span className="label">Объявления из</span>
        {m?.sources.map((s) => (
          <Link to="/about#sources" className="src-tile" key={s.key}>
            <span className={`src-mark src-mark--${s.state === "active" ? s.key : "na"}`}>{s.label[0].toUpperCase()}</span>
            <div><b style={{ fontSize: 13.5 }}>{s.label}</b>
              <div className="st">{s.state === "active" ? `подключён · ${fmtNum(s.active_listings)}` : "нужен доступ от источника"}</div></div>
          </Link>
        ))}
        <span className="xs" style={{ flex: 1, minWidth: 220 }}>Qonys не публикует объявления — только собирает разрешённые данные и считает показатели района.</span>
      </section>

      <section className="sec-sm wrap">
        <span className="label">Окружение</span>
        <h2 className="h2 mt-8">Что вокруг дома — видно до просмотра</h2>
        <p className="p mt-8" style={{ maxWidth: 640 }}>Для каждого объекта с точными координатами мы считаем расстояние по прямой до школ, детсадов, магазинов, аптек, клиник, остановок и парков (данные OpenStreetMap) и показываем их на карте.</p>
        <div className="grid3 mt-24" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(150px,1fr))", gap: 14 }}>
          {AROUND.map(([k, label]) => (
            <div className="cat-tile" key={k}><span className="infra-ico"><Icon name={CATEGORY_ICON[k]} /></span><b style={{ color: "var(--navy)" }}>{label}</b><span className="xs">расстояние — по карте</span></div>
          ))}
        </div>
      </section>

      <section className="sec-sm wrap">
        <span className="label">Экология и трафик</span>
        <h2 className="h2 mt-8">Три уровня — понятные и проверяемые</h2>
        <div className="grid2 mt-24" style={{ alignItems: "start" }}>
          <div className="card" style={{ padding: 20 }}>
            <h3 className="h4">Экологическая чистота района</h3>
            <div className="levels mt-12">
              <div className="level-box"><span className="pill pill--hi">Высокий</span><p className="sm mt-8">PM2.5 в сутки ≤ {m?.methodology.pm25_thresholds.high_max ?? 15} мкг/м³</p></div>
              <div className="level-box"><span className="pill pill--mid">Средний</span><p className="sm mt-8">PM2.5 до {m?.methodology.pm25_thresholds.mid_max ?? 35} мкг/м³</p></div>
              <div className="level-box"><span className="pill pill--low">Низкий</span><p className="sm mt-8">PM2.5 выше {m?.methodology.pm25_thresholds.mid_max ?? 35} мкг/м³</p></div>
            </div>
            <p className="sm mt-12">Если рядом есть датчики (sensor.community) — берём измерения; если нет — модель CAMS, и это явно помечено. Промышленный объект ближе {m?.methodology.industry_penalty_m ?? 1000} м снижает уровень на ступень. Нет данных — так и пишем.</p>
            <Link className="link-arrow mt-12" to="/about#env">Методика<Icon name="arrow" /></Link>
          </div>
          <TrafficWidget />
        </div>
      </section>

      <section className="sec-sm wrap">
        <div className="between wrapflex gap-16"><h2 className="h2">Лучшая экология в базе</h2><Link to="/search?sort=env" className="link-arrow">Все объявления<Icon name="arrow" /></Link></div>
        <div className="mt-24">
          {best.error ? <ErrorState message={best.error} onRetry={best.reload} /> : best.loading ? <CardsSkeleton n={3} />
            : best.data?.items.length ? <div className="cards cards--3">{best.data.items.map((i) => <ListingCard key={i.id} item={i} />)}</div>
            : <div className="state"><p className="p">В базе пока нет объявлений. Включите источник в настройках (см. README) и дождитесь синхронизации.</p></div>}
        </div>
      </section>

      <section className="sec-sm wrap">
        <div className="between wrapflex gap-16"><h2 className="h2">Свежие объявления</h2><Link to="/search" className="link-arrow">Все объявления<Icon name="arrow" /></Link></div>
        <div className="mt-24">
          {recent.error ? <ErrorState message={recent.error} onRetry={recent.reload} /> : recent.loading ? <CardsSkeleton n={3} />
            : <div className="cards cards--3">{recent.data?.items.map((i) => <ListingCard key={i.id} item={i} />)}</div>}
        </div>
      </section>

      {!!f?.cities.length && (
        <section className="sec-sm wrap">
          <h2 className="h2">Популярные города</h2>
          <div className="grid3 mt-24" style={{ gridTemplateColumns: "repeat(auto-fill,minmax(250px,1fr))" }}>
            {f.cities.slice(0, 4).map((c) => (
              <Link key={c.name} className={`city-tile${CITY_PHOTO[c.name] ? "" : " city-tile--plain"}`} to={`/search?city=${encodeURIComponent(c.name)}`}>
                {CITY_PHOTO[c.name] ? <img src={CITY_PHOTO[c.name]} alt="" loading="lazy" /> : <span className="city-initial" aria-hidden="true">{c.name.charAt(0)}</span>}
                <div><b>{c.name}</b><span className="xs" style={{ color: "#DCE5F2" }}>{fmtNum(c.count)} {plural(c.count, ["объявление", "объявления", "объявлений"])}</span></div>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="sec-sm wrap">
        <div className="cta">
          <div style={{ maxWidth: 640 }}>
            <h2 className="h2" style={{ color: "#fff" }}>Мы не продаём недвижимость. Мы помогаем выбирать её.</h2>
            <p style={{ color: "#B9C7DA", marginTop: 10 }}>Каждый показатель — с источником и временем обновления. Чего не знаем — не придумываем.</p>
          </div>
          <div className="row gap-12 wrapflex"><Link className="btn btn--ghost" to="/about">Как это работает</Link><Link className="btn btn--accent" to="/search">Расширенные фильтры</Link></div>
        </div>
      </section>
    </>
  );
}
