# -*- coding: utf-8 -*-
"""Screens 05–08: property details, comparison, auth, favorites."""
from data import *

# ---------------------------------------------------------------- 05 DETAILS
def details():
    p = BY["p07"]
    sl = p["seller"]
    near = [("school", "Школа №148", "450 м", "6 мин пешком", 1),
            ("cart", "Магазин Magnum", "200 м", "3 мин пешком", 1),
            ("pharmacy", "Аптека «Береке»", "350 м", "5 мин пешком", 1),
            ("bus", "Остановка «Достык»", "150 м", "2 мин пешком", 1),
            ("kinder", "Детский сад №62", "280 м", "4 мин пешком", 1),
            ("tree", "Парк «Сайран»", "800 м", "11 мин пешком", 0),
            ("hospital", "ГКБ №12", "1,2 км", "16 мин пешком", 0)]
    near_rows = "".join(f'''<div class="nr"><span class="nr-ic">{I(ic)}</span><span class="nr-nm">{nm}</span>
        <span class="nr-w">{w}</span><span class="nr-d num{' hi' if hi else ''}">{d}</span></div>'''
        for ic, nm, d, w, hi in near)
    meters = "".join(f'''<div class="sc-row"><span class="sc-k">{k}</span>
        <div class="meter{' mid' if v<80 else ''}" style="flex:1"><i style="width:{v}%"></i></div>
        <span class="sc-v num">{v}</span></div>''' for k, v in SCORE_ROWS)
    factors = "".join(f'''<div class="factor"><div class="factor-h"><span>{n}</span><b>{v}</b></div>
        <div class="meter" style="margin-bottom:6px"><i style="width:{m}%"></i></div>
        <div class="xs">{d}</div></div>''' for n, v, m, d in ENV_FACTORS)
    tbars = "".join(f'<i class="{"on" if i==9 else ""}" style="height:{v*5+6}px"></i>' for i, v in enumerate(T_CHART))

    chars = [("Комнаты", "2"), ("Общая площадь", "66 м²"), ("Площадь кухни", "12 м²"),
             ("Этаж", "6 из 10"), ("Этажность дома", "10"), ("Год постройки", "2019"),
             ("Материал дома", "Монолит-кирпич"), ("Тип дома", "Жилой комплекс"),
             ("Состояние", "Современный ремонт"), ("Санузел", "Раздельный"), ("Балкон", "Лоджия, 6 м²"),
             ("Мебель", "Частично"), ("Паркинг", "Подземный"), ("Лифт", "2 пассажирских")]
    char_html = "".join(f'<div class="kv"><span class="k">{k}</span><span class="v">{v}</span></div>'
                        for k, v in chars)

    body = nav("buy") + f'''
<main>
<div class="wrap" style="padding:22px 0 0">
  <div class="breadcrumb"><a href="01_homepage.html">Главная</a>{I("chev")}
    <a href="03_search_results.html">Квартиры в Алматы</a>{I("chev")}<b>ул. Достык, 210</b></div>
</div>

<div class="wrap" style="padding:14px 0 0">
  <div class="between" style="align-items:flex-end;margin-bottom:16px">
    <div>
      <div class="row gap-8" style="margin-bottom:8px">
        <span class="tag" style="background:#F1F5FA">{src_badge(p)}</span>
        <span class="tag">{I("cal")}Объявление от 12.11.2026</span>
        <span class="tag" style="background:#FFF6E5;color:#8A5F1C">{I("alert")}Демо-объявление</span>
      </div>
      <h1 class="h1">2-комнатная квартира, 66 м²</h1>
      <div class="addr-lg">{I("pin")}Алматы, Медеуский р-н, ул. Достык, 210 · ЖК Mountain View</div>
    </div>
    <div class="row gap-8">
      <button class="btn btn--ghost">{I("heart")}В избранное</button>
      <button class="btn btn--ghost">{I("scale")}Сравнить</button>
      <button class="btn btn--ghost">{I("share")}Поделиться</button>
    </div>
  </div>

  <div class="gal">
    <div class="gal-main"><img src="../../assets/photos/int-01.jpg" alt="Гостиная">
      <span class="gal-count">{I("expand")}18 фото</span></div>
    <div class="gal-side">
      <div class="gal-s"><img src="../../assets/photos/int-04.jpg" alt=""><span>Кухня</span></div>
      <div class="gal-s"><img src="../../assets/photos/int-09.jpg" alt=""><span>Спальня</span></div>
      <div class="gal-s"><img src="../../assets/photos/int-11.jpg" alt=""><span>Ванная</span></div>
    </div>
  </div>

  <div class="det-grid">
    <div class="det-main">
      <div class="price-block">
        <div>
          <div class="price-lg num">58 400 000 ₸</div>
          <div class="sm num" style="margin-top:4px">885 000 ₸ за м² · возможна ипотека</div>
        </div>
        <div class="row gap-8">
          {env_pill(p)}{tr_pill(p)}{score(p, )}
        </div>
      </div>

      <div class="detail-sec" style="margin-top:16px">
        <div class="sec-head">
          <div>
            <span class="label">Первоисточник объявления</span>
            <div class="row gap-12" style="margin-top:10px">
              <span class="src-mark src-mark--{src_of(p)["cls"]}" style="width:40px;height:40px;border-radius:11px;font-size:13px">{src_of(p)["mark"]}</span>
              <div>
                <div class="h4" style="font-size:17px">{src_of(p)["name"]}</div>
                <div class="xs" style="margin-top:2px">Объявление {p["sid"]} · обновлено {p["upd"]}</div>
              </div>
            </div>
          </div>
          <a class="btn btn--primary" href="#">Открыть оригинальное объявление{I("ext")}</a>
        </div>
        <div class="note">{I("info")}<span>Qonys не является автором этого объявления. Все характеристики,
          фотографии и контакты взяты с {src_of(p)["name"]} — проверяйте актуальность на сайте-источнике.</span></div>
      </div>

      <div class="detail-sec">
        <h2 class="h3">Описание</h2>
        <p class="p-ink" style="margin-top:12px">Светлая квартира с панорамными окнами на горы Заилийского Алатау.
          Кухня-гостиная 24 м², две спальни, гардеробная. Дом монолитный, 2019 года, консьерж, подземный паркинг,
          два лифта. Окна во двор и на юг — солнечно весь день.</p>
        <p class="p-ink" style="margin-top:10px">Двор закрытый, без машин, с детской площадкой. До школы №148 —
          450 метров, до Magnum — 200 метров, остановка у дома.</p>
        <div class="row gap-8" style="margin-top:14px;flex-wrap:wrap">
          <span class="chip chip--soft">{I("sofa")}С мебелью</span>
          <span class="chip chip--soft">{I("key")}Свободна</span>
          <span class="chip chip--soft">{I("shield")}Не заложена</span>
          <span class="chip chip--soft">{I("building")}Паркинг</span>
          <span class="chip chip--soft">{I("dog")}Можно с животными</span>
        </div>
      </div>

      <div class="detail-sec">
        <div class="sec-head"><h2 class="h3">Характеристики</h2>
          <span class="xs">по данным {src_of(p)["name"]}</span></div>
        <div class="char-grid">{char_html}</div>
      </div>

      <div class="detail-sec">
        <div class="sec-head">
          <h2 class="h3">Расположение</h2>
          <span class="xs">Точный адрес совпадает с источником</span>
        </div>
        <div class="det-map">
          <img src="../../assets/map/almaty-view.png" alt="Карта расположения">
          <div class="dm-pin">{I("home")}</div>
          <div class="dm-demo"><span class="demo-tag">{I("alert")}демо</span>
            <span>Yandex Maps API не подключён</span></div>
        </div>
        <div class="between" style="margin-top:12px">
          <span class="xs">Алматы, Медеуский р-н, ул. Достык, 210 · 43.2360, 76.9560</span>
          <a class="link-ext" href="#">Открыть в Yandex Maps{I("ext")}</a>
        </div>
      </div>

      <div class="detail-sec">
        <div class="sec-head">
          <div class="row gap-10" style="align-items:center">
            <h2 class="h3">Экологическая чистота</h2>
            <span class="pill pill--hi" style="height:28px">{I("leaf")}Высокий уровень</span>
          </div>
          <span class="demo-tag">{I("alert")}демо-данные</span>
        </div>
        <p class="p" style="max-width:600px">Район получил высокий уровень: среднегодовой индекс загрязнения
          воздуха ниже нормы, промышленных объектов в радиусе 2 км нет, доля озеленения — 34%.</p>
        <div style="margin-top:6px">{factors}</div>
        <div class="note" style="margin-top:14px">{I("info")}<span>Методика: качество воздуха — Казахстанский
          индекс загрязнения атмосферы; промышленные объекты и озеленение — данные OpenStreetMap. Оценка района,
          а не конкретной квартиры. Для районов без данных показывается «Недостаточно данных».</span></div>
      </div>

      <div class="detail-sec">
        <div class="sec-head">
          <div>
            <h2 class="h3">Трафик рядом</h2>
            <p class="xs" style="margin-top:4px">Загруженность дорог в радиусе 800 м</p>
          </div>
          <span class="pill pill--tr-low" style="height:28px">{I("car")}Низкий уровень</span>
        </div>
        <div class="tr-block">
          <div class="tr-sum">
            <span class="tr-num num" style="font-size:34px">3</span><span class="tr-of">/ 10</span>
            <div class="xs" style="margin-top:6px">Утро буднего дня</div>
          </div>
          <div style="flex:1">
            <div class="t-chart" style="height:52px">{tbars}</div>
            <div class="t-labels">{''.join(f"<span>{h}</span>" for h in ["07","09","11","13","15","17","19","21"])}</div>
          </div>
          <div class="tr-facts">
            <div><span class="dim">Замер</span><b>12.11.2026, 09:40</b></div>
            <div><span class="dim">Ближайшая магистраль</span><b>Аль-Фараби, 380 м</b></div>
            <div><span class="dim">Пик вечером</span><b>7 баллов, 18:00–19:30</b></div>
          </div>
        </div>
        <div class="note" style="margin-top:12px">{I("clock")}<span>Уровень загруженности зависит от времени суток
          и дня недели и обновляется каждые 15 минут. Сейчас показаны тестовые значения: Yandex Traffic API
          не подключён к демо-сборке.</span></div>
      </div>
    </div>

    <aside class="det-side">
      <div class="seller">
        <div class="row gap-12">
          <img class="avatar" src="../../assets/photos/int-12.jpg" alt="">
          <div>
            <div class="h4" style="font-size:16px">{sl["name"]}</div>
            <div class="xs" style="margin-top:2px">{sl["type"]} · {sl["agency"]}</div>
          </div>
        </div>
        <div class="seller-rows">
          <div><span class="k">{I("phone")}Телефон</span>
            <span class="v num">{sl["phone"]}</span></div>
          <div><span class="k">{I("mail")}E-mail</span>
            <span class="v" style="color:var(--muted-2)">Не указано</span></div>
          <div><span class="k">{I("user")}Тип</span><span class="v">{sl["type"]}</span></div>
          <div><span class="k">{I("building")}Агентство</span><span class="v">{sl["agency"]}</span></div>
        </div>
        <button class="btn btn--primary btn--block" style="margin-top:14px">{I("phone")}Показать телефон</button>
        <button class="btn btn--ghost btn--block" style="margin-top:8px">{I("mail")}Написать сообщение</button>
        <div class="seller-src">
          {src_badge(p)}
          <a class="src-link" href="#">Все 7 объявлений{I("ext")}</a>
        </div>
        <p class="xs" style="margin-top:10px;text-align:center;line-height:1.5">Контакт взят из объявления
          {src_of(p)["name"]}. Qonys показывает только публичные данные.</p>
      </div>

      <div class="side-note">
        <span class="label">Ипотека</span>
        <div class="h4" style="margin-top:8px;font-size:16px">от 312 000 ₸ / мес</div>
        <p class="xs" style="margin-top:6px">Первый взнос 20%, 20 лет, 14,5% годовых</p>
        <a class="link-arrow" style="font-size:13px;margin-top:10px" href="#">Рассчитать{I("arrow")}</a>
      </div>

      <div class="side-note">
        <span class="label">Данные</span>
        <div class="kv" style="margin-top:8px"><span class="k">Источник</span><span class="v">{src_of(p)["name"]}</span></div>
        <div class="kv"><span class="k">ID объявления</span><span class="v">{p["sid"]}</span></div>
        <div class="kv"><span class="k">Обновлено</span><span class="v">{p["upd"]}</span></div>
        <div class="kv"><span class="k">Экология</span><span class="v">{p["env"]}</span></div>
      </div>
    </aside>
  </div>
</div>

<section class="near-sec"><div class="wrap">
  <div class="between" style="align-items:flex-end;margin-bottom:22px">
    <div>
      <span class="label" style="color:var(--teal)">Инфраструктура</span>
      <h2 class="h2" style="margin-top:10px">Что находится рядом?</h2>
      <p class="p" style="margin-top:8px">Расстояния измерены по пешеходным маршрутам от подъезда</p>
    </div>
    <span class="chip chip--teal">{I("target")}Радиус 1,5 км</span>
  </div>
  <div class="near-grid">
    <div class="near-list">{near_rows}
      <div class="nr-foot">{I("walk")}Расстояния по пешеходным маршрутам, а не по прямой</div>
      <div class="nr-sum">
        <span class="label">Ещё рядом</span>
        <div class="row gap-8" style="margin-top:9px;flex-wrap:wrap">
          <span class="tag">{I("school")}4 школы</span><span class="tag">{I("cart")}6 магазинов</span>
          <span class="tag">{I("pharmacy")}9 аптек</span><span class="tag">{I("tree")}2 парка</span>
        </div>
      </div>
    </div>
    <div class="near-map">
      <img src="../../assets/map/almaty-map.png" alt="">
      <div class="nm-radius"></div>
      <div class="nm-home">{I("home")}</div>
      <div class="poi poi--school" style="left:68%;top:36%">{I("school")}</div>
      <div class="poi poi--shop" style="left:34%;top:42%">{I("cart")}</div>
      <div class="poi poi--health" style="left:30%;top:70%">{I("pharmacy")}</div>
      <div class="poi poi--park" style="left:70%;top:74%">{I("tree")}</div>
      <div class="poi poi--bus" style="left:52%;top:24%">{I("bus")}</div>
      <div class="nm-label">1,5 км вокруг дома</div>
    </div>
    <div class="near-score">
      <div class="ns-top">
        <div>
          <span class="label">Оценка среды</span>
          <div class="row gap-8" style="margin-top:6px;align-items:baseline">
            <span class="ns-num num">94</span><span class="xs">из 100</span>
          </div>
          <div class="xs" style="margin-top:4px;color:#14715F;font-weight:600">Отличная среда</div>
        </div>
        <div class="dial">{dial(94)}</div>
      </div>
      <div class="ns-rows">{meters}</div>
      <div class="ns-foot">{I("info")}Оценка выше, чем у 92% квартир в Алматы</div>
      <div class="ns-cta">
        <a class="btn btn--ghost btn--sm btn--block" href="04_interactive_map.html">{I("layers")}Показать район на карте</a>
        <a class="link-arrow" style="font-size:12.5px;margin-top:10px;justify-content:center" href="#">Как считается оценка{I("arrow")}</a>
      </div>
    </div>
  </div>
</div></section>
</main>''' + data_bar() + footer()

    css = '''
    .addr-lg{display:flex;align-items:center;gap:8px;margin-top:8px;font-size:14.5px;color:#4A576B}
    .addr-lg svg{width:16px;height:16px;color:var(--muted-2)}
    .gal{display:grid;grid-template-columns:1fr 372px;gap:8px;height:486px;overflow:hidden}
    .gal>*{min-height:0}
    .gal-main{position:relative;border-radius:16px 4px 4px 16px;overflow:hidden;background:#DDE3EB;min-height:0}
    .gal-main img,.gal-s img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
    .gal-count{position:absolute;right:14px;bottom:14px;height:34px;padding:0 12px;border-radius:9px;
      background:rgba(255,255,255,.95);display:flex;align-items:center;gap:7px;font-size:12.5px;font-weight:600;color:var(--navy)}
    .gal-count svg{width:15px;height:15px}
    .gal-side{display:grid;grid-template-rows:1fr 1fr 1fr;gap:8px;min-height:0}
    .gal-s{position:relative;overflow:hidden;background:#DDE3EB;min-height:0}
    .gal-s:nth-child(1){border-radius:4px 16px 4px 4px}
    .gal-s:nth-child(3){border-radius:4px 4px 16px 4px}
    .gal-s span{position:absolute;left:10px;bottom:8px;font-size:11px;font-weight:600;color:#fff;
      background:rgba(23,43,77,.66);padding:2px 7px;border-radius:5px}
    .det-grid{display:grid;grid-template-columns:1fr 372px;gap:28px;padding:20px 0 8px;align-items:start}
    .price-block{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px 22px;
      display:flex;align-items:center;justify-content:space-between;box-shadow:var(--sh-1)}
    .price-lg{font-family:var(--display);font-size:38px;font-weight:700;letter-spacing:-.025em;color:var(--navy);line-height:1.1}
    .row.gap-10{gap:10px}
    .det-main{min-width:0}
    .char-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 36px}
    .char-grid .kv{padding:9px 0}
    .det-map{position:relative;height:280px;border-radius:12px;overflow:hidden;background:#E9E5DE;margin-top:4px}
    .det-map>img{width:100%;height:100%;object-fit:cover}
    .dm-pin{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:36px;height:36px;border-radius:50%;
      background:var(--navy);border:3px solid #fff;box-shadow:0 4px 12px rgba(0,0,0,.3);display:flex;align-items:center;justify-content:center}
    .dm-pin svg{width:17px;height:17px;color:#fff}
    .dm-demo{position:absolute;left:12px;top:12px;display:flex;align-items:center;gap:7px;background:rgba(255,255,255,.96);
      border-radius:8px;padding:5px 9px;font-size:10.5px;color:#6B5A38;box-shadow:var(--sh-1)}
    .det-side{display:flex;flex-direction:column;gap:16px;position:sticky;top:20px}
    .seller{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px;box-shadow:var(--sh-1)}
    .seller-rows{margin-top:14px;border-top:1px solid var(--line)}
    .seller-rows div{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-bottom:1px solid var(--line);
      font-size:12.5px}
    .seller-rows .k{display:flex;align-items:center;gap:6px;color:var(--muted)}
    .seller-rows .k svg{width:13px;height:13px}
    .seller-rows .v{color:var(--navy);font-weight:600}
    .seller-src{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:12px;
      padding-top:12px;border-top:1px solid var(--line)}
    .side-note{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;box-shadow:var(--sh-1)}
    .side-note .kv{padding:7px 0;font-size:12.5px}
    .near-sec{background:#fff;border-top:1px solid var(--line);margin-top:36px;padding:52px 0}
    .near-grid{display:grid;grid-template-columns:1fr 396px 356px;gap:18px;align-items:stretch}
    .near-list{background:#fff;border:1px solid var(--line);border-radius:16px;padding:6px 20px 16px;
      box-shadow:var(--sh-1);display:flex;flex-direction:column}
    .nr{display:flex;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid var(--line)}
    .nr:last-child{border-bottom:0}
    .nr-ic{width:32px;height:32px;border-radius:9px;background:#F1F5F9;display:flex;align-items:center;justify-content:center;flex:none}
    .nr-ic svg{width:16px;height:16px;color:#54657C}
    .nr-nm{font-size:14px;color:var(--ink);flex:1;font-weight:500}
    .nr-w{font-size:12px;color:var(--muted-2)}
    .nr-d{font-size:14px;font-weight:700;color:var(--navy);min-width:62px;text-align:right}
    .nr-d.hi{color:#14715F}
    .nr-foot{display:flex;gap:8px;align-items:center;padding:12px 0;font-size:11.5px;color:var(--muted);
      border-top:1px solid var(--line);margin-top:2px}
    .nr-foot svg{width:14px;height:14px;color:var(--muted-2);flex:none}
    .nr-sum{margin-top:auto;background:#F7F9FC;border-radius:11px;padding:13px 14px}
    .nr-sum .tag{background:#fff;border:1px solid var(--line)}
    .near-map{position:relative;border-radius:16px;overflow:hidden;border:1px solid var(--line);background:#E9E5DE}
    .near-map>img{width:100%;height:100%;object-fit:cover}
    .nm-radius{position:absolute;left:50%;top:52%;width:250px;height:250px;margin:-125px 0 0 -125px;border-radius:50%;
      background:rgba(32,165,138,.12);border:1.5px solid rgba(32,165,138,.5)}
    .nm-home{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);width:34px;height:34px;border-radius:50%;
      background:var(--navy);border:3px solid #fff;display:flex;align-items:center;justify-content:center}
    .nm-home svg{width:16px;height:16px;color:#fff}
    .nm-label{position:absolute;left:12px;bottom:12px;background:#fff;border-radius:7px;padding:5px 9px;font-size:11px;
      font-weight:600;color:var(--navy);box-shadow:var(--sh-1)}
    .near-score{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px;box-shadow:var(--sh-1);
      display:flex;flex-direction:column}
    .ns-top{display:flex;align-items:flex-start;justify-content:space-between;padding-bottom:14px;border-bottom:1px solid var(--line)}
    .ns-num{font-family:var(--display);font-size:40px;font-weight:700;letter-spacing:-.03em;color:var(--teal);line-height:1}
    .ns-rows{display:flex;flex-direction:column;gap:10px;padding:16px 0}
    .ns-foot{display:flex;gap:7px;align-items:flex-start;font-size:11.5px;color:var(--muted);
      background:#F7F9FC;border-radius:9px;padding:9px 10px}
    .ns-foot svg{width:14px;height:14px;flex:none;margin-top:1px}
    .ns-cta{margin-top:auto;padding-top:14px;display:flex;flex-direction:column}
    .ns-rows .sc-k{width:94px;font-size:12px;letter-spacing:-.01em}
    .ns-rows .sc-v{width:22px;font-size:12.5px}
    .ns-rows .sc-row{gap:9px}
    .tr-block{display:flex;gap:22px;align-items:flex-end;margin-top:8px}
    .tr-sum{display:flex;align-items:baseline;gap:3px;flex-wrap:wrap;min-width:96px}
    .tr-facts{display:flex;flex-direction:column;gap:6px;font-size:11.5px;min-width:200px}
    .tr-facts div{display:flex;justify-content:space-between;gap:12px;padding-bottom:5px;border-bottom:1px solid var(--line)}
    .tr-facts b{color:var(--navy);font-weight:600}
    '''
    return page("05_property_details.html", "Qonys — объект", body, css)

def dial(v):
    import math
    r = 30; c = 2*math.pi*r; off = c*(1-v/100)
    return f'''<svg width="72" height="72" viewBox="0 0 72 72">
      <circle cx="36" cy="36" r="{r}" fill="none" stroke="#EDF0F5" stroke-width="6"/>
      <circle cx="36" cy="36" r="{r}" fill="none" stroke="#20A58A" stroke-width="6" stroke-linecap="round"
        stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" transform="rotate(-90 36 36)"/></svg>'''

# ---------------------------------------------------------------- 06 COMPARE
def compare():
    items = [BY["p01"], BY["p07"], BY["p04"]]
    heads = ""
    for p in items:
        heads += f'''<th><div class="cmp-head">
          <div class="cmp-photo"><img src="../../assets/photos/{p["img"]}" alt="">
            <button class="fav">{I("x")}</button>
            <span class="cmp-src">{src_badge(p)}</span></div>
          <div class="cmp-hb">
            <div class="cmp-price num">{p["price"]} ₸</div>
            <div class="cmp-t">{p["title"]}</div>
            <div class="cmp-a">{p["addr"]}</div>
          </div></div></th>'''
    heads += f'''<th><div class="cmp-add">
        <span class="cmp-add-ic">{I("plus")}</span>
        <div class="h4" style="font-size:15px;margin-top:12px">Добавить объект</div>
        <p class="xs" style="margin-top:6px">Из избранного или результатов поиска</p>
        <button class="btn btn--ghost btn--sm" style="margin-top:14px">Выбрать</button>
      </div></th>'''

    rows = [
        ("Цена", [f'<b class="num">{p["price"]} ₸</b>' for p in items], [1]),
        ("Цена за м²", [f'<span class="num">{p["ppm"]} ₸</span>' for p in items], [0]),
        ("Площадь", [f'<span class="num">{p["area"]} м²</span>' for p in items], [2]),
        ("Комнаты", [p["rooms"] for p in items], []),
        ("Этаж", [f'{p["floor"]} из {p["floors"]}' for p in items], []),
        ("Год постройки", [p["year"] for p in items], [2]),
        ("Тип дома", [p["house"] for p in items], []),
        ("Источник", [src_badge(p) for p in items], []),
        ("Продавец", [f'{p["seller"]["type"]}' for p in items], []),
        ("Телефон", [f'<span class="num">{p["seller"]["phone"] or "Не указано"}</span>' for p in items], []),
        ("Экология района", [env_pill(p, True) for p in items], []),
        ("Трафик", [tr_pill(p) for p in items], []),
        ("Оценка среды", [f'<span class="score"><i class="d"></i><b class="num">{p["score"]}</b></span>'
                          for p in items], [1]),
    ]
    body_rows = ""
    for name, vals, best in rows:
        cells = "".join(f'<td class="{"best" if i in best else ""}">{v}</td>' for i, v in enumerate(vals))
        body_rows += f'<tr><td class="rowlabel">{name}</td>{cells}<td></td></tr>'

    body = nav("buy") + f'''
<main>
<div class="cmp-head-sec"><div class="wrap">
  <div class="breadcrumb"><a href="01_homepage.html">Главная</a>{I("chev")}<a href="#">Избранное</a>{I("chev")}<b>Сравнение</b></div>
  <div class="between" style="margin-top:14px">
    <div>
      <h1 class="h1">Сравнение объектов</h1>
      <p class="p" style="margin-top:8px">3 объекта из 3 источников · лучшее значение в каждой строке подсвечено</p>
    </div>
    <div class="row gap-8">
      <span class="chip">{I("info")}Данные на 12.11.2026, 09:40</span>
      <button class="btn btn--ghost">{I("share")}Поделиться</button>
    </div>
  </div>
</div></div>

<div class="wrap" style="padding:24px 0 56px">
  <div class="cmp-wrap">
    <table class="cmp">
      <thead><tr>
        <th class="rowlabel" style="background:#FBFCFE">
          <span class="label">Объект</span>
          <div class="xs" style="margin-top:8px;max-width:120px">Уберите объект кнопкой ×</div>
        </th>
        {heads}
      </tr></thead>
      <tbody>{body_rows}</tbody>
    </table>
  </div>

  <div class="cmp-note">
    <span class="cn-ic">{I("info")}</span>
    <div>
      <b>Как читать сравнение</b>
      <p class="sm" style="margin-top:3px">Зелёным выделено лучшее значение: меньшая цена, большая площадь,
        более чистая экология и менее загруженные дороги. Телефоны и источники указаны так же, как в объявлениях.</p>
    </div>
    <a class="btn btn--ghost btn--sm" href="05_property_details.html">Открыть первый объект</a>
  </div>
</div>
</main>''' + data_bar() + footer()

    css = '''
    .cmp-head-sec{padding:24px 0 22px;background:#fff;border-bottom:1px solid var(--line)}
    .cmp-wrap{background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:var(--sh-1)}
    .cmp thead th{background:#fff}
    .cmp thead th.rowlabel{border-right:1px solid var(--line)}
    .cmp-photo{position:relative;height:160px;overflow:hidden;background:#DDE3EB}
    .cmp-photo img{width:100%;height:100%;object-fit:cover}
    .cmp-photo .fav{position:absolute;right:10px;top:10px;width:26px;height:26px;border-radius:7px;
      background:rgba(255,255,255,.94);display:flex;align-items:center;justify-content:center}
    .cmp-photo .fav svg{width:12px;height:12px;color:#5C6A80}
    .cmp-src{position:absolute;left:10px;bottom:10px;background:rgba(255,255,255,.95);border-radius:6px;
      padding:3px 7px}
    .cmp-hb{padding:13px 18px 16px}
    .cmp-price{font-family:var(--display);font-size:20px;font-weight:700;letter-spacing:-.02em;color:var(--navy)}
    .cmp-t{font-size:13.5px;font-weight:600;color:var(--ink);margin-top:5px}
    .cmp-a{font-size:12px;color:var(--muted);margin-top:3px;line-height:1.4}
    .cmp-add{padding:24px 20px;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;
      height:100%;background:#FBFCFE}
    .cmp-add-ic{width:44px;height:44px;border-radius:12px;border:1.5px dashed var(--line-2);display:flex;
      align-items:center;justify-content:center;color:var(--muted)}
    .cmp-add-ic svg{width:20px;height:20px}
    .cmp tbody td:first-child{background:#FBFCFE;border-right:1px solid var(--line)}
    .cmp tbody tr:last-child td{border-bottom:0}
    .cmp td+td,.cmp th+th{border-left:1px solid #F2F5F9}
    .cmp .rowlabel{width:180px}
    .cmp-note{display:flex;align-items:center;gap:14px;margin-top:18px;background:#fff;border:1px solid var(--line);
      border-radius:14px;padding:16px 18px;box-shadow:var(--sh-1)}
    .cn-ic{width:34px;height:34px;border-radius:9px;background:#F1F5F9;display:flex;align-items:center;justify-content:center;flex:none}
    .cn-ic svg{width:17px;height:17px;color:var(--blue)}
    .cmp-note .btn{margin-left:auto}
    .cmp-note b{font-size:13.5px;color:var(--navy)}
    '''
    return page("06_property_comparison.html", "Qonys — сравнение", body, css)

# ---------------------------------------------------------------- 07 AUTH
def auth():
    body = f'''
<div class="auth">
  <div class="auth-l">
    <div class="auth-lin">
      {logo()}
      <div class="auth-card">
        <div class="tabs"><span class="tab is-on">Вход</span><span class="tab">Регистрация</span></div>
        <h2 class="h2" style="margin-top:24px;font-size:30px">Войдите в Qonys</h2>
        <p class="p" style="margin-top:8px">Сохраняйте объекты, сравнивайте районы по экологии и трафику
          и получайте новые объявления по вашим фильтрам.</p>

        <div class="auth-form">
          <label class="fl">Телефон или e-mail</label>
          <div class="field-box" style="height:52px">
            <span class="prefix">+7</span><input value="701 234 56 78" readonly>
          </div>
          <label class="fl" style="margin-top:16px">Пароль</label>
          <div class="field-box" style="height:52px">{I("lock")}
            <input type="password" value="············" readonly>
            <span class="eye">{I("eyeoff")}</span>
          </div>
          <div class="between" style="margin-top:12px">
            <label class="check" style="padding:0"><span class="box on">{I("check")}</span>Запомнить меня</label>
            <a class="sm" href="#" style="color:var(--blue);font-weight:600">Забыли пароль?</a>
          </div>
          <a class="btn btn--primary btn--block btn--lg" style="margin-top:20px" href="01_homepage.html">Войти</a>
          <div class="or"><span>или</span></div>
          <button class="btn btn--ghost btn--block btn--lg">{I("mail")}Продолжить с Google</button>
          <button class="btn btn--ghost btn--block btn--lg" style="margin-top:10px">{I("phone")}Войти по SMS-коду</button>
          <p class="xs" style="margin-top:20px;text-align:center;line-height:1.6">
            Регистрируясь, вы принимаете <a href="#" style="color:var(--blue)">условия использования</a>
            и <a href="#" style="color:var(--blue)">политику конфиденциальности</a> Qonys.</p>
        </div>
      </div>
      <div class="auth-foot"><span>© 2026 Qonys</span><span>Помощь</span><span>Русский · Қазақша</span></div>
    </div>
  </div>

  <div class="auth-r">
    <img src="../../assets/photos/hero-ridge.jpg" alt="Алматы и Заилийский Алатау" style="object-position:50% 48%">
    <div class="ar-veil"></div>
    <div class="ar-top">{logo(True)}</div>
    <div class="ar-content">
      <div class="ar-score">
        <div class="between"><span class="xs" style="color:#5A6779;font-weight:600">Район · ул. Достык, 210</span>
          <span class="pill pill--hi">{I("leaf")}Экология: высокий</span></div>
        <div class="ar-srows">
          <div><span>Воздух</span><b class="num">ИЗА 4,2</b></div>
          <div><span>Трафик</span><b>низкий · 09:40</b></div>
          <div><span>Школа</span><b class="num">380 м</b></div>
        </div>
      </div>
      <h2 class="h2" style="color:#fff;font-size:34px;margin-top:auto">Найдите не просто жильё.<br>Найдите место для жизни.</h2>
      <div class="ar-bullets">
        <span>{I("check")}4 источника объявлений</span>
        <span>{I("check")}Экология и трафик района</span>
        <span>{I("check")}Телефон продавца в карточке</span>
      </div>
    </div>
  </div>
</div>'''

    css = '''
    body{background:#fff}
    .auth{display:grid;grid-template-columns:1fr 660px;min-height:100vh}
    .auth-l{display:flex;flex-direction:column;padding:36px 0 28px}
    .auth-lin{width:480px;margin:0 auto;display:flex;flex-direction:column;flex:1}
    .auth-card{margin-top:48px}
    .tabs{display:flex;gap:28px;border-bottom:1px solid var(--line)}
    .tab{font-size:15px;font-weight:600;color:var(--muted);padding-bottom:13px;position:relative}
    .tab.is-on{color:var(--navy)}
    .tab.is-on:after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:2px;background:var(--navy);border-radius:2px}
    .auth-form{margin-top:22px}
    .fl{display:block;font-size:12px;font-weight:600;color:#4A576B;margin-bottom:7px}
    .prefix{font-size:15px;font-weight:600;color:var(--navy);padding-right:10px;border-right:1px solid var(--line);margin-right:2px}
    .eye{color:var(--muted-2)}
    .or{display:flex;align-items:center;gap:12px;margin:18px 0;color:var(--muted-2);font-size:12px}
    .or:before,.or:after{content:"";height:1px;background:var(--line);flex:1}
    .auth-foot{display:flex;justify-content:space-between;font-size:12px;color:var(--muted-2);margin-top:36px}
    .auth-r{position:relative;overflow:hidden;background:#172B4D;display:flex;flex-direction:column;padding:36px 40px}
    .auth-r>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
    .ar-veil{position:absolute;inset:0;background:linear-gradient(180deg,rgba(23,43,77,.78) 0%,rgba(23,43,77,.38) 30%,rgba(23,43,77,.72) 58%,rgba(23,43,77,.97) 100%)}
    .ar-top{position:relative;z-index:2}
    .ar-top .logo-sub{color:#9FB1CB!important}
    .ar-content{position:relative;z-index:2;margin-top:auto;display:flex;flex-direction:column;gap:26px}
    .ar-score{background:#fff;border-radius:14px;padding:14px 16px;box-shadow:0 12px 32px -12px rgba(0,0,0,.35);width:352px}
    .ar-srows{display:flex;justify-content:space-between;margin-top:11px;padding-top:11px;border-top:1px solid var(--line)}
    .ar-srows div{display:flex;flex-direction:column;gap:2px;font-size:11px;color:var(--muted)}
    .ar-srows b{color:var(--navy);font-size:12.5px}
    .ar-bullets{display:flex;flex-wrap:wrap;gap:8px 18px;padding-top:18px;border-top:1px solid rgba(255,255,255,.18)}
    .ar-bullets span{display:flex;align-items:center;gap:7px;font-size:12.5px;color:#D6E1EE}
    .ar-bullets svg{width:14px;height:14px;color:#5FD3B8}
    '''
    return page("07_authentication.html", "Qonys — вход", body, css)

# ---------------------------------------------------------------- 08 FAVORITES
def favorites():
    items = [BY["p07"], BY["p01"], BY["p03"], BY["p06"]]
    rows = ""
    for p in items:
        rows += f'''<article class="frow">
          <div class="fr-photo"><img src="../../assets/photos/{p["img"]}" alt="">
            <button class="fr-fav" title="Убрать из избранного">{I("heart")}</button>
            <span class="fr-src">{src_badge(p)}</span></div>
          <div class="fr-body">
            <div class="between" style="align-items:flex-start">
              <div>
                <div class="fr-price num">{p["price"]} ₸ <span class="num">{p["ppm"]} ₸/м²</span></div>
                <div class="fr-t">{p["title"]}</div>
                <div class="fr-a">{I("pin")}{p["addr"]}</div>
              </div>
              {score(p)}
            </div>
            <div class="row gap-16" style="margin-top:10px">
              <span class="spec">{I("home")}{p["rooms"]} комн.</span>
              <span class="spec">{I("area")}{p["area"]} м²</span>
              <span class="spec">{I("layers")}{p["floor"]}/{p["floors"]} эт.</span>
              <span class="spec">{I("cal")}{p["year"]}</span>
            </div>
            <div class="card-status" style="margin-top:10px">{env_pill(p)}{tr_pill(p)}</div>
            <div class="fr-seller">{I("phone")}{p["seller"]["phone"] or "Не указано"}
              <span class="dim">·</span> {p["seller"]["type"]}
              <a class="src-link" href="#" style="margin-left:auto">Открыть оригинал{I("ext")}</a></div>
          </div>
          <div class="fr-act">
            <a class="btn btn--primary btn--sm" href="05_property_details.html" style="width:100%">Открыть</a>
            <button class="btn btn--ghost btn--sm" style="width:100%">{I("scale")}Сравнить</button>
            <button class="btn btn--quiet btn--sm" style="width:100%;color:var(--muted)">{I("x")}Убрать</button>
          </div>
        </article>'''

    body = nav("buy") + f'''
<main>
<div class="fav-head"><div class="wrap">
  <div class="breadcrumb"><a href="01_homepage.html">Главная</a>{I("chev")}<b>Избранное</b></div>
  <div class="between" style="margin-top:16px;align-items:flex-end">
    <div>
      <h1 class="h1">Избранное</h1>
      <p class="p" style="margin-top:8px">4 объекта из 3 источников · 3 из них можно сравнить прямо сейчас</p>
    </div>
    <div class="row gap-8">
      <span class="chip">{I("sliders")}Сортировка: по дате{I("chev")}</span>
      <button class="btn btn--ghost">{I("scale")}Сравнить выбранные (3)</button>
      <a class="btn btn--primary" href="06_property_comparison.html">Перейти к сравнению{I("arrow")}</a>
    </div>
  </div>
  <div class="fav-tabs">
    <span class="ftab is-on">Квартиры <b class="num">4</b></span>
    <span class="ftab">Дома <b class="num">0</b></span>
    <span class="ftab">Недавно просмотренные <b class="num">12</b></span>
    <span class="ftab">Подписки на поиск <b class="num">2</b></span>
  </div>
</div></div>

<div class="wrap fav-layout">
  <div class="fav-list">{rows}</div>

  <aside class="fav-side">
    <div class="fs-card">
      <span class="label">Сравнение</span>
      <div class="h4" style="margin-top:8px;font-size:16px">Выбрано 3 объекта</div>
      <div class="fs-thumbs">
        <div><img src="../../assets/photos/p01.jpg" alt=""></div>
        <div><img src="../../assets/photos/p07.jpg" alt=""></div>
        <div><img src="../../assets/photos/p04.jpg" alt=""></div>
      </div>
      <p class="xs" style="margin-top:10px">Сравнение показывает разницу в цене, площади, экологии и трафике.</p>
      <a class="btn btn--primary btn--block" style="margin-top:12px" href="06_property_comparison.html">Сравнить 3 объекта</a>
    </div>

    <div class="fs-card">
      <span class="label">Подписка на поиск</span>
      <div class="h4" style="margin-top:8px;font-size:16px">2-комнатные, Алматы,<br>экология высокая</div>
      <div class="row gap-8" style="margin-top:10px;flex-wrap:wrap">
        <span class="tag">до 60 млн ₸</span><span class="pill pill--tr-low">трафик низкий</span>
      </div>
      <p class="xs" style="margin-top:10px">12 новых объявлений за неделю из 3 источников</p>
      <button class="btn btn--ghost btn--block btn--sm" style="margin-top:10px">Настроить уведомления</button>
    </div>

    <div class="fs-help">
      <span class="fs-h-ic">{I("heart")}</span>
      <div><b>Зачем это нужно</b>
        <p class="xs" style="margin-top:4px">Избранное хранится в аккаунте. Если объявление снято с источника,
          Qonys помечает его как недоступное.</p></div>
    </div>
  </aside>
</div>
</main>''' + data_bar() + footer()

    css = '''
    .fav-head{padding:24px 0 0;background:#fff;border-bottom:1px solid var(--line)}
    .fav-tabs{display:flex;gap:26px;margin-top:22px}
    .ftab{font-size:14px;font-weight:500;color:var(--muted);padding-bottom:14px;position:relative;display:flex;gap:7px;align-items:center}
    .ftab b{font-size:11.5px;font-weight:600;background:#F1F4F9;border-radius:5px;padding:1px 6px;color:var(--muted)}
    .ftab.is-on{color:var(--navy);font-weight:600}
    .ftab.is-on:after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:2px;background:var(--navy)}
    .ftab.is-on b{background:var(--navy);color:#fff}
    .fav-layout{display:flex;gap:24px;padding:24px 0 56px;align-items:flex-start}
    .fav-list{flex:1;display:flex;flex-direction:column;gap:14px}
    .frow{display:grid;grid-template-columns:250px 1fr 164px;background:#fff;border:1px solid var(--line);
      border-radius:16px;overflow:hidden;box-shadow:var(--sh-1)}
    .fr-photo{position:relative;background:#DDE3EB;min-height:214px}
    .fr-photo img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
    .fr-fav{position:absolute;top:10px;right:10px;width:30px;height:30px;border-radius:8px;background:rgba(255,255,255,.95);
      display:flex;align-items:center;justify-content:center}
    .fr-fav svg{width:15px;height:15px;color:var(--rose);fill:var(--rose)}
    .fr-src{position:absolute;left:10px;bottom:10px;background:rgba(255,255,255,.95);border-radius:6px;padding:3px 7px}
    .fr-body{padding:14px 18px;min-width:0}
    .fr-price{font-family:var(--display);font-size:21px;font-weight:700;letter-spacing:-.02em;color:var(--navy)}
    .fr-price span{font-size:12px;font-weight:500;color:var(--muted);font-family:var(--sans);letter-spacing:0;margin-left:6px}
    .fr-t{font-size:14px;font-weight:600;color:var(--ink);margin-top:4px}
    .fr-a{display:flex;align-items:center;gap:6px;font-size:12px;color:var(--muted);margin-top:3px}
    .fr-a svg{width:14px;height:14px;color:var(--muted-2)}
    .spec{display:flex;align-items:center;gap:6px;font-size:12.5px;color:#4A576B}
    .spec svg{width:14px;height:14px;color:var(--muted-2)}
    .fr-seller{display:flex;align-items:center;gap:6px;margin-top:10px;padding-top:9px;border-top:1px solid var(--line);
      font-size:11.5px;color:var(--muted)}
    .fr-seller svg{width:13px;height:13px;color:var(--teal)}
    .fr-act{padding:14px;border-left:1px solid var(--line);display:flex;flex-direction:column;gap:8px;
      justify-content:center;background:#FCFDFE}
    .fav-side{width:300px;flex:none;display:flex;flex-direction:column;gap:14px}
    .fs-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;box-shadow:var(--sh-1)}
    .fs-thumbs{display:flex;gap:6px;margin-top:12px}
    .fs-thumbs div{flex:1;height:54px;border-radius:8px;overflow:hidden;background:#DDE3EB}
    .fs-thumbs img{width:100%;height:100%;object-fit:cover}
    .fs-help{display:flex;gap:11px;padding:16px 18px;background:#F1F5FA;border-radius:14px}
    .fs-h-ic{width:32px;height:32px;border-radius:9px;background:#fff;display:flex;align-items:center;justify-content:center;flex:none}
    .fs-h-ic svg{width:16px;height:16px;color:var(--teal)}
    .fs-help b{font-size:13px;color:var(--navy)}
    '''
    return page("08_favorites.html", "Qonys — избранное", body, css)