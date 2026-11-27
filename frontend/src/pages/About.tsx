import { useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import { Icon } from "../components/Icon";
import { ErrorState } from "../components/States";
import { useApi } from "../hooks/useApi";
import { api } from "../services/api";
import { fmtDate, fmtNum } from "../utils/format";
import { ROAD_LABEL } from "../utils/labels";

const STATE: Record<string, { cls: string; text: string }> = {
  active: { cls: "pill--hi", text: "подключён" },
  disabled: { cls: "pill--na", text: "выключен" },
  requires_authorization: { cls: "pill--warn", text: "нужен доступ" },
};

export default function About() {
  const { hash } = useLocation();
  const meta = useApi((s) => api.meta(s), "meta");
  const m = meta.data;
  useEffect(() => {
    if (hash && m) document.getElementById(hash.slice(1))?.scrollIntoView({ behavior: "smooth" });
  }, [hash, m]);
  const th = m?.methodology;

  return (
    <div className="wrap prose" style={{ paddingTop: 28, maxWidth: 940 }}>
      <div className="breadcrumb"><Link to="/">Главная</Link><Icon name="chev" /><b>О платформе</b></div>
      <h1 className="h1 mt-12">Как работает Qonys</h1>
      <p className="p mt-12">Qonys — агрегатор: он не публикует объявления и не продаёт недвижимость. Он собирает разрешённые данные из внешних источников, приводит их к единому виду и добавляет то, чего нет в каталогах: экологию района, оценку дорожной нагрузки и инфраструктуру рядом — на карте.</p>

      <h3 className="h3" id="sources">Источники объявлений</h3>
      <p className="p">Мы подключаем только те каналы, которые разрешены условиями источника. Если разрешения нет, источник остаётся выключенным, и это видно здесь — мы ничего не «подставляем».</p>
      {meta.error && <ErrorState message={meta.error} onRetry={meta.reload} />}
      <div className="cmp-wrap mt-16" style={{ overflowX: "auto" }}>
        <table className="table">
          <thead><tr><th>Источник</th><th>Статус</th><th>Как получаем данные</th><th>Объявлений</th><th>Последняя успешная синхронизация</th></tr></thead>
          <tbody>
            {m?.sources.map((s) => (
              <tr key={s.key}>
                <td><b>{s.label}</b></td>
                <td><span className={`pill ${STATE[s.state].cls}`}>{STATE[s.state].text}</span><div className="xs mt-8" style={{ maxWidth: 220 }}>{s.detail}</div></td>
                <td style={{ maxWidth: 380 }}>{s.access}</td>
                <td className="num">{fmtNum(s.active_listings)}</td>
                <td>{fmtDate(s.last_success_at)}{s.last_error && <div className="xs" style={{ color: "#A2453C" }}>Последняя ошибка: {s.last_error}</div>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3 className="h3" id="data">Как мы собираем и обновляем данные</h3>
      <ul className="p">
        <li>{m?.sync_interval_min ? `Серверная синхронизация раз в ${m.sync_interval_min} мин` : "Серверная синхронизация выключена на этом сервере (запускается вручную или по расписанию извне)"}: новые объявления добавляются, изменённые — обновляются, пропавшие — помечаются «снято с публикации» и пропадают из поиска.</li>
        <li>Повторы отсекаются по паре «источник + ID объявления» и по совпадению координат, комнат, площади и этажа между разными источниками.</li>
        <li>Для каждого объявления храним дату последней проверки. Если источник недоступен или объявление давно не подтверждалось (порог — {m?.stale_after_hours ?? 72} ч), карточка получает пометку «может быть устарело».</li>
        <li>Телефон показываем только тогда, когда источник публикует его открыто. Если номер раскрывается по кнопке «Показать номер», мы его не извлекаем и пишем «Номер не указан».</li>
        <li>Оригинальный URL и ID объявления хранятся внутри системы для сверки и обновлений; на страницы источников мы не ссылаемся — название источника указано на каждой карточке и странице объекта.</li>
        <li>Курс USD/KZT для фильтра цены — официальный курс Нацбанка РК{m?.usd_kzt ? ` (${m.usd_kzt.rate.toLocaleString("ru-RU")} ₸ на ${m.usd_kzt.date ?? "—"})` : ""}.</li>
      </ul>

      <h3 className="h3" id="env">Экологическая чистота района</h3>
      <p className="p">Уровень считается по среднесуточным PM2.5 и PM10 (мкг/м³), а затем корректируется по промышленным объектам рядом.</p>
      <table className="table mt-12">
        <thead><tr><th>Уровень</th><th>PM2.5</th><th>PM10</th></tr></thead>
        <tbody>
          <tr><td><span className="pill pill--hi">Высокий</span></td><td>≤ {th?.pm25_thresholds.high_max}</td><td>≤ {th?.pm10_thresholds.high_max}</td></tr>
          <tr><td><span className="pill pill--mid">Средний</span></td><td>≤ {th?.pm25_thresholds.mid_max}</td><td>≤ {th?.pm10_thresholds.mid_max}</td></tr>
          <tr><td><span className="pill pill--low">Низкий</span></td><td>&gt; {th?.pm25_thresholds.mid_max}</td><td>&gt; {th?.pm10_thresholds.mid_max}</td></tr>
        </tbody>
      </table>
      <ul className="p">
        <li><b>Измерено:</b> медиана показаний уличных датчиков <a href="https://sensor.community" target="_blank" rel="noreferrer">sensor.community</a> (ODbL) в радиусе {th ? th.sensor_radius_m / 1000 : 3} км, среднее за 24 часа. В Казахстане таких датчиков немного, поэтому рядом их часто нет.</li>
        <li><b>Модель:</b> если датчиков рядом нет, берём модель Copernicus CAMS через <a href="https://open-meteo.com" target="_blank" rel="noreferrer">Open-Meteo</a> (ячейка ≈ 11 км). Это не измерение у дома, и в карточке оценка помечена как «модель».</li>
        <li><b>Промышленность:</b> объект из OpenStreetMap ближе {th?.industry_penalty_m} м снижает уровень на одну ступень. Полнота OSM неравномерна.</li>
        <li>Нет ни датчиков, ни модели — показываем «Недостаточно данных».</li>
        <li>Пороги — ориентиры ВОЗ (2021) и US EPA, а не юридическая оценка.</li>
      </ul>

      <h3 className="h3" id="traffic">Трафик</h3>
      <p className="p">В карточке объекта «Трафик» — это <b>оценка по дорожной сети</b> рядом с домом (классы дорог в OpenStreetMap), а не живые пробки. Правила:</p>
      <ul className="p">
        {th?.traffic_rules.map((r, i) => (
          <li key={i}>«{{ high: "высокий", mid: "средний", low: "низкий" }[r.level]}» — {r.classes.map((c) => ROAD_LABEL[c] ?? c).join(" / ")} ближе {r.within_m} м.</li>
        ))}
        <li>«Низкий» — если ни одно условие не выполнено.</li>
      </ul>
      <p className="p">Живые пробки показывает слой Яндекс Карт (на карте и на странице объекта; он доступен при выбранной карте Яндекс — у карты OpenStreetMap такого слоя нет): общий балл города 0–10 и цвет дорог, с временем замера. Яндекс не отдаёт по этому слою значение для конкретного дома, поэтому мы не выдаём живые данные за свойство объекта. Загруженность зависит от времени суток и дня недели.</p>

      <h3 className="h3" id="around">Окружение</h3>
      <p className="p">Школы, детские сады, клиники, аптеки, магазины, торговые центры, остановки, парки, университеты, кафе, спорт и важные дороги берутся из OpenStreetMap (ODbL). Расстояние — по прямой между координатами объекта и объекта инфраструктуры (для парков — до ближайшей границы); пешеходный маршрут длиннее. Если координаты объявления приблизительные, это явно указано, а круг на карте показывает область неопределённости.</p>

      <h3 className="h3" id="limits">Ограничения данных</h3>
      <ul className="p">
        <li>Мы показываем информацию источника как есть: цена, фото и описание принадлежат продавцу, статус мог измениться после нашей последней проверки.</li>
        <li>Не все источники сообщают материал дома, состояние, санузел, мебель, парковку, лифт. Если поля нет, фильтр по нему такие объявления не покажет — мы не додумываем значения.</li>
        <li>Карта OSM может быть неполной (особенно вне Алматы и Астаны); «нет рядом» означает «нет в OSM».</li>
        <li>Крупные источники (krisha.kz, olx.kz) не подключены без разрешения владельцев; база отражает только подключённые источники и не равна всему рынку.</li>
        <li>Фотографии на главной — Pexels (свободная лицензия). Карты — © Яндекс или © участники OpenStreetMap, в зависимости от выбранной карты.</li>
      </ul>
    </div>
  );
}
