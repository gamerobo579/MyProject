import { useState } from "react";
import type { Freshness, Level } from "../types/api";
import { timeAgo } from "../utils/format";
import { ENV_CLASS, ENV_WORD, SOURCE_MARK, TR_CLASS } from "../utils/labels";
import { Icon } from "./Icon";

/** Source label with the site's own favicon; falls back to a colour monogram if it cannot be loaded. */
export function SourceBadge({ source, plain = false }: { source: { key: string; label: string }; plain?: boolean }) {
  const [broken, setBroken] = useState(false);
  return (
    <span className="source" title={`Источник: ${source.label}`}>
      {broken ? (
        <span className={`src-mark src-mark--${source.key}`}>{SOURCE_MARK[source.key] ?? source.label[0].toUpperCase()}</span>
      ) : (
        <img src={`https://${source.label}/favicon.ico`} alt="" width={20} height={20} referrerPolicy="no-referrer" loading="lazy" decoding="async"
          style={{ borderRadius: 5, background: "#fff" }} onError={() => setBroken(true)} />
      )}
      <span className="src-name">{!plain && "Источник: "}<b style={{ fontWeight: 600 }}>{source.label}</b></span>
    </span>
  );
}

export function EnvPill({ level }: { level: Level | null }) {
  return level ? (
    <span className={`pill ${ENV_CLASS[level]}`} title="Экологическая чистота района: измерения PM2.5/PM10 или модель + данные OSM. Подробности на странице объекта.">
      <Icon name="leaf" />Экология: {ENV_WORD[level]}
    </span>
  ) : (
    <span className="pill pill--na" title="Недостаточно данных для оценки экологии"><Icon name="leaf" />Экология: нет данных</span>
  );
}

export function TrafficPill({ level }: { level: Level | null }) {
  return level ? (
    <span className={`pill ${TR_CLASS[level]}`} title="Оценка по классу ближайших дорог (OpenStreetMap). Это не онлайн-пробки — они меняются в течение дня.">
      <Icon name="car" />Трафик: {ENV_WORD[level]}
    </span>
  ) : (
    <span className="pill pill--na" title="Недостаточно данных о дорогах"><Icon name="car" />Трафик: нет данных</span>
  );
}

export function InfraScore({ score }: { score: number | null }) {
  if (score == null) return null;
  const cls = score >= 5 ? "" : score >= 3 ? " score--mid" : " score--low";
  return (
    <span className={`score${cls}`} title="Сколько из 7 категорий (школа, детсад, магазин, аптека, клиника, остановка, парк) в пределах 1 км">
      <i className="d" /><b className="num">{score}</b><span className="of">/7</span>
    </span>
  );
}

const FRESH_HINT: Record<Freshness["state"], string> = {
  verified: "Источник подтвердил, что объявление опубликовано, при последней проверке.",
  outdated: "Объявление давно не перепроверялось — оно могло измениться или быть снято.",
  source_unavailable: "Источник сейчас недоступен, последнюю проверку выполнить не удалось — данные могут быть неактуальны.",
  removed: "Источник больше не публикует это объявление.",
};

/** Data-reliability state: verified / outdated / source unavailable / removed (never shows an unchecked listing as confirmed). */
export function FreshnessBadge({ f }: { f: Freshness }) {
  const text = { verified: `Проверено ${timeAgo(f.last_verified_at)}`, outdated: "Может быть устарело",
    source_unavailable: "Источник временно недоступен", removed: "Снято с публикации" }[f.state];
  return <span className={`fresh fresh--${f.state}`} title={FRESH_HINT[f.state]}><Icon name={f.state === "verified" ? "check" : "alert"} />{text}</span>;
}
