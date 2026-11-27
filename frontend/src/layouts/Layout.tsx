import { useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { IconSprite, Icon } from "../components/Icon";
import { useApi } from "../hooks/useApi";
import { useAuth } from "../hooks/useAuth";
import { useCompare } from "../hooks/useCompare";
import { api } from "../services/api";
import { useMapProvider } from "../services/mapConfig";
import { fmtDate, fmtNum } from "../utils/format";

function Logo({ dark = false }: { dark?: boolean }) {
  return (
    <Link to="/" className={`logo${dark ? " logo--dark" : ""}`} aria-label="Qonys — на главную">
      <span className="logo-mark"><i /></span>
      <span><span className="logo-word">Qonys</span><span className="logo-sub" style={dark ? { color: "#8FA2BE" } : undefined}>Қоныс · Қазақстан</span></span>
    </Link>
  );
}

function Nav() {
  const { user, favorites, logout } = useAuth();
  const { ids } = useCompare();
  const [open, setOpen] = useState(false);
  const nav = useNavigate();
  const cls = ({ isActive }: { isActive: boolean }) => `nav-link${isActive ? " is-active" : ""}`;
  const close = () => setOpen(false);
  const loc = useLocation();
  const isRent = loc.pathname === "/search" && new URLSearchParams(loc.search).get("tx")?.startsWith("rent");
  return (
    <header className="nav">
      <div className="nav-in">
        <Logo />
        <nav className={`nav-links${open ? " is-open" : ""}`} aria-label="Основная навигация" onClick={close}>
          <NavLink className={({ isActive }) => `nav-link${isActive && !isRent ? " is-active" : ""}`} to="/search?tx=sale">Купить</NavLink>
          <NavLink className={() => `nav-link${isRent ? " is-active" : ""}`} to="/search?tx=rent_long">Аренда</NavLink>
          <NavLink className={cls} to="/map">Карта</NavLink>
          <NavLink className={cls} to="/about">Как это работает</NavLink>
        </nav>
        <div className="nav-right">
          <Link className="icon-btn" to="/favorites" title="Избранное" aria-label={`Избранное: ${favorites.size}`}>
            <Icon name="heart" />{favorites.size > 0 && <span className="dot num">{favorites.size}</span>}
          </Link>
          <Link className="icon-btn" to="/compare" title="Сравнение" aria-label={`Сравнение: ${ids.length}`}>
            <Icon name="scale" />{ids.length > 0 && <span className="dot num">{ids.length}</span>}
          </Link>
          <span className="nav-divider" />
          {user ? (
            <>
              <span className="nav-user" title={user.email}>{user.name || user.email}</span>
              <button className="btn btn--ghost btn--sm" onClick={() => { logout(); nav("/"); }}>Выйти</button>
            </>
          ) : (
            <Link className="btn btn--primary btn--sm" to="/auth">Войти</Link>
          )}
          <button className="icon-btn nav-burger" aria-label="Меню" aria-expanded={open} onClick={() => setOpen((o) => !o)}><Icon name={open ? "x" : "list"} /></button>
        </div>
      </div>
    </header>
  );
}

function DataBar() {
  const { data } = useApi((s) => api.meta(s), "meta");
  const active = data?.sources.filter((s) => s.state === "active") ?? [];
  const waiting = data?.sources.filter((s) => s.state !== "active") ?? [];
  const failing = active.filter((s) => s.last_error);
  return (
    <div className="data-bar">
      <div className="wrap">
        <Icon name="info" />
        {data ? (
          <>
            <span><b>{fmtNum(data.total_active)}</b> актуальных объявлений · последнее обновление источников: {fmtDate(data.last_success_at)}</span>
            <span className="sep-d" />
            <span>подключены: {active.map((s) => s.label).join(", ") || "нет"}{waiting.length ? ` · ждут доступа: ${waiting.map((s) => s.label).join(", ")}` : ""}</span>
            {failing.length > 0 && <><span className="sep-d" /><span style={{ color: "#8A5F1C" }}>⚠ {failing.map((s) => s.label).join(", ")}: источник недоступен, данные могут быть устаревшими</span></>}
          </>
        ) : <span>Загрузка статуса источников…</span>}
        <Link to="/about#data" className="link-arrow" style={{ marginLeft: "auto", fontSize: 12 }}>Как мы собираем данные<Icon name="arrow" /></Link>
      </div>
    </div>
  );
}

function Footer() {
  const { data } = useApi((s) => api.meta(s), "meta");
  const { provider } = useMapProvider();
  return (
    <footer className="footer">
      <div className="wrap">
        <div className="cols">
          <div>
            <Logo dark />
            <p style={{ fontSize: 14, lineHeight: 1.6, color: "#9FB1CB", marginTop: 16, maxWidth: 310 }}>
              Поиск недвижимости Казахстана по объявлениям из открытых источников — с экологией, трафиком и инфраструктурой рядом.
            </p>
          </div>
          <div><h6>Покупателям</h6>
            <Link to="/search?tx=sale&type=apartment&city=Алматы">Квартиры в Алматы</Link>
            <Link to="/search?tx=sale&type=apartment&city=Астана">Квартиры в Астане</Link>
            <Link to="/search?type=house">Дома и дачи</Link>
            <Link to="/map">Поиск по карте</Link>
            <Link to="/about#env">Экология районов</Link></div>
          <div><h6>Источники</h6>
            {data?.sources.map((s) => <Link key={s.key} to="/about#sources">{s.label}{s.state !== "active" ? " (нужен доступ)" : ""}</Link>)}
            <Link to="/about#sources">Правила агрегации</Link></div>
          <div><h6>Платформа</h6>
            <Link to="/about">О Qonys</Link><Link to="/about#env">Как работает оценка</Link><Link to="/about#limits">Ограничения данных</Link><Link to="/favorites">Избранное</Link></div>
        </div>
        <div className="bottom">
          <span>© {new Date().getFullYear()} Qonys. Qonys не публикует объявления и не является их автором.</span>
          <span>{provider === "yandex" ? "Карты © Яндекс · данные OpenStreetMap (ODbL)" : "Карты и данные © участники OpenStreetMap (ODbL)"}, sensor.community (ODbL), Open-Meteo / Copernicus CAMS</span>
        </div>
      </div>
    </footer>
  );
}

export function Layout({ bare = false }: { bare?: boolean }) {
  return (
    <>
      <IconSprite />
      <Nav />
      <main><Outlet /></main>
      {!bare && <DataBar />}
      {!bare && <Footer />}
    </>
  );
}
