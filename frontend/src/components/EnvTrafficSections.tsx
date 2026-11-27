import type { Detail } from "../types/api";
import type { TrafficState } from "../types/map";
import { fmtDate, fmtDist } from "../utils/format";
import { ENV_CLASS, ENV_WORD, ROAD_LABEL, TR_CLASS } from "../utils/labels";
import { Icon } from "./Icon";
import { MapSwitch } from "./MapView";
import { CAN_SWITCH, useMapProvider } from "../services/mapConfig";

const KIND_LABEL: Record<string, string> = { measured: "измерение", modeled: "модель", osm: "OpenStreetMap" };

export function EnvSection({ l }: { l: Detail }) {
  const e = l.env;
  return (
    <section className="detail-sec" id="env">
      <div className="sec-head">
        <div><h2 className="h3">Экологическая чистота</h2>
          <p className="sm mt-8">Воздух (PM2.5 / PM10) и промышленные объекты рядом. Измерения и оценки помечены по-разному.</p></div>
        {e?.level ? <span className={`pill pill--lg ${ENV_CLASS[e.level]}`}><Icon name="leaf" />{ENV_WORD[e.level][0].toUpperCase() + ENV_WORD[e.level].slice(1)} уровень</span>
          : <span className="pill pill--lg pill--na">Недостаточно данных</span>}
      </div>
      {!e ? (
        <div className="note"><Icon name="info" /><span>Оценка ещё не рассчитана: нужны координаты и завершённая синхронизация окружения.</span></div>
      ) : (
        <>
          <p className="p-ink">{e.explanation}</p>
          {e.basis === "modeled" && <div className="note note--warn mt-12"><Icon name="alert" /><span>Это <b>модельная оценка</b> (Copernicus CAMS, сетка ≈ 11 км), а не измерение у дома. Ближайших датчиков sensor.community нет.</span></div>}
          <div className="mt-16">
            {e.factors.map((f) => (
              <div className="factor" key={f.key}>
                <div className="factor-h"><span>{f.label}</span>
                  <span className="row gap-8"><b className="num">{f.key === "industry" || f.key === "green" ? (typeof f.value === "number" ? fmtDist(f.value) : f.value) : `${f.value} ${f.unit}`}</b><span className={`kind kind--${f.kind}`}>{KIND_LABEL[f.kind]}</span></span></div>
                <div className="xs">{f.note}</div>
              </div>
            ))}
            {!e.factors.length && <p className="sm">Показателей нет.</p>}
          </div>
          <div className="note mt-16"><Icon name="info" /><span>
            Методика: PM2.5 за сутки ≤ 15 мкг/м³ — высокий, ≤ 35 — средний, выше — низкий (ориентиры ВОЗ 2021 и US EPA); PM10 — ≤ 45 / ≤ 100. Промышленный объект ближе 1 км снижает уровень на ступень.
            Источники: {e.sources.map((s) => `${s.name} (${s.license})`).join("; ") || "—"}. Рассчитано: {fmtDate(e.updated_at)}.</span></div>
        </>
      )}
    </section>
  );
}

export function TrafficSection({ l, live, trafficOn, setTrafficOn }: { l: Detail; live: TrafficState | null; trafficOn: boolean; setTrafficOn: (b: boolean) => void }) {
  const t = l.traffic;
  const { liveTraffic } = useMapProvider();
  const time = live?.timestamp ? new Date(live.timestamp * 1000).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }) : null;
  return (
    <section className="detail-sec" id="traffic">
      <div className="sec-head">
        <div><h2 className="h3">Трафик рядом</h2>
          <p className="sm mt-8">Две разные вещи: постоянная оценка дорожной сети у дома и живые пробки Яндекса.</p></div>
        {t?.level ? <span className={`pill pill--lg ${TR_CLASS[t.level]}`}><Icon name="car" />Нагрузка: {ENV_WORD[t.level]}</span> : <span className="pill pill--lg pill--na">Недостаточно данных</span>}
      </div>
      <div className="grid2">
        <div>
          <h3 className="h4">Дорожная сеть у дома</h3>
          <p className="sm mt-8">{t?.note ?? "Оценка не рассчитана."}</p>
          {t?.roads.length ? (
            <div className="mt-12">{t.roads.map((r, i) => <div className="kv" key={i}><span className="k">{r.name ?? "дорога без названия"} · {ROAD_LABEL[r.class] ?? r.class}</span><span className="v num">{fmtDist(r.distance_m)}</span></div>)}</div>
          ) : null}
          {t && <p className="xs mt-8">Рассчитано: {fmtDate(t.updated_at)}. Источник: OpenStreetMap (ODbL).</p>}
        </div>
        <div>
          <h3 className="h4">Пробки сейчас · Яндекс</h3>
          {!liveTraffic ? (
            <>
              <p className="sm mt-8">Живые пробки есть только в слое Яндекс Карт. Сейчас выбрана карта OpenStreetMap — у неё нет данных о пробках, поэтому мы ничего не показываем и не оцениваем «на глаз».</p>
              {CAN_SWITCH && <div className="mt-12"><MapSwitch inline /></div>}
              <p className="xs mt-12">Оценка «Нагрузка» слева — постоянная, по классу ближайших дорог OpenStreetMap — доступна при любой карте.</p>
            </>
          ) : live && live.level != null ? (
            <div className="traffic-live mt-12"><span className="tl-score num">{live.level}</span>
              <div><b style={{ color: "var(--navy)" }}>{live.level} из 10 баллов</b><div className="xs">город под картой · замер Яндекса в {time}</div></div></div>
          ) : (
            <p className="sm mt-8">{trafficOn ? "Ждём ответ слоя пробок Яндекса…" : "Слой выключен. Включите его, чтобы увидеть живые пробки и балл города."}</p>
          )}
          {liveTraffic && <>
            <button className={`btn btn--sm mt-12 ${trafficOn ? "btn--ghost is-on" : "btn--ghost"}`} onClick={() => setTrafficOn(!trafficOn)}><Icon name="car" />{trafficOn ? "Скрыть пробки на карте" : "Показать пробки на карте"}</button>
            <p className="xs mt-12">Яндекс показывает общий балл (0–10) для города и цвет участков дорог. Загруженность зависит от времени суток и дня недели — это не постоянное значение объекта.</p>
          </>}
        </div>
      </div>
    </section>
  );
}
