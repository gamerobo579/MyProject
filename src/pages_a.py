# -*- coding: utf-8 -*-
"""Screens 01–04: homepage, search with advanced filters, results, map."""
from data import *

# ---------------------------------------------------------------- 01 HOME
def homepage():
    tiles = ""
    dists = ["до 500 м", "до 700 м", "до 400 м", "до 500 м", "до 2 км", "до 300 м", "до 1 км"]
    for (ic, name, _), d in zip(INFRA, dists):
        tiles += f'''<a class="inf-tile" href="02_property_search.html">
          <span class="inf-tile-ic">{I(ic)}</span><span class="inf-tile-n">{name}</span>
          <span class="inf-tile-d">{d}</span></a>'''

    src_strip = "".join(f'''<div class="src-cell">
        <span class="src-mark src-mark--{s["cls"]}" style="width:26px;height:26px;font-size:11px">{s["mark"]}</span>
        <div><b>{s["name"]}</b><span>{s["note"]}</span></div></div>''' for s in SOURCES.values())

    env_levels = [("Высокий", "hi", "Чистый воздух, нет производств в радиусе 2 км, много зелени"),
                  ("Средний", "mid", "Отдельные магистрали рядом, промышленность за пределами района"),
                  ("Низкий", "low", "Промзона или крупные магистрали в радиусе 1 км")]
    env_rows = "".join(f'''<div class="lvl">
        <span class="pill pill--{k}" style="width:104px;justify-content:center">{n}</span>
        <span class="lvl-d">{d}</span></div>''' for n, k, d in env_levels)

    cities = [("Алматы", "city-avenue.jpg", "6 240", "от 24,7 млн ₸", "50% 56%"),
              ("Астана", "astana-dusk.jpg", "3 180", "от 31,2 млн ₸", "50% 78%"),
              ("Шымкент", "p05.jpg", "1 420", "от 18,9 млн ₸", "50% 62%")]
    city_html = "".join(f'''<a class="city" href="#">
        <div class="photo"><img src="../../assets/photos/{img}" alt="" style="object-position:{op}"></div>
        <div class="city-b"><div class="city-n">{n}</div>
        <div class="city-m">{cnt} объявлений · {pr}</div></div></a>''' for n, img, cnt, pr, op in cities)
    city_html += f'''<a class="city city--all" href="#">
        <div class="city-all-b">
          <span class="label" style="color:#8FA2BE">Вся страна</span>
          <div class="city-n" style="margin-top:8px">Все города<br>Казахстана</div>
          <div class="city-m" style="margin-top:6px">14 городов · 12 480 объявлений</div>
        </div>
        <span class="city-all-arr">{I("arrow")}</span></a>'''

    tbars = "".join(f'<i class="{"on" if i==9 else ""}" style="height:{v*6+8}px"></i>' for i, v in enumerate(T_CHART))
    tlabels = "".join(f"<span>{h}</span>" for h in ["07", "09", "11", "13", "15", "17", "19", "21"])

    body = nav("buy") + f'''
<main>
  <section class="hero"><div class="wrap">
    <div class="hero-grid">
      <div>
        <span class="eyebrow"><i class="dot"></i>4 источника · 12 480 объявлений · 14 городов</span>
        <h1 class="display">Найдите не просто жильё.<br>Найдите <span class="accent">место для жизни</span>.</h1>
        <p class="hero-p">Qonys собирает квартиры и дома из krisha.kz, korter.kz, olx.kz и homsters.kz
          и показывает то, чего нет в объявлениях: экологию района, загруженность дорог и инфраструктуру рядом.</p>
        <div class="hero-stats">
          <div class="stat"><b class="num">12 480</b><span>объявлений из 4 источников</span></div>
          <div class="v-d"></div>
          <div class="stat"><b class="num">09:40</b><span>последнее обновление</span></div>
          <div class="v-d"></div>
          <div class="stat"><b class="num">7</b><span>категорий инфраструктуры</span></div>
        </div>
      </div>
      <div class="hero-r">
        <div class="hero-photo"><img src="../../assets/photos/hero-almaty.jpg" alt="Алматы, вид на город и горы Заилийского Алатау"></div>
        <div class="hero-float">
          <div class="hf-top"><span class="hf-t">Экология района</span>
            <span class="pill pill--hi">{I("leaf")}Высокий</span></div>
          <div class="hf-mid">
            <div><span>Качество воздуха</span><b class="num">ИЗА 4,2</b></div>
            <div><span>Промзоны в 2 км</span><b>нет</b></div>
            <div><span>Трафик сейчас</span><b>средний · 09:40</b></div>
          </div>
          <div class="hf-foot">{I("pin")}Алматы, ул. Достык, 210 · korter.kz</div>
        </div>
        <div class="hero-cap">{I("pin")}Алматы · Медеуский район</div>
      </div>
    </div>

    <div class="searchbar">
      <div class="cell" style="width:196px">
        <span class="label">Город</span>
        <span class="field-v">{I("pin")}Алматы{I("chev")}</span>
      </div><div class="sep"></div>
      <div class="cell" style="width:168px">
        <span class="label">Сделка</span>
        <span class="field-v">{I("key")}Купить{I("chev")}</span>
      </div><div class="sep"></div>
      <div class="cell" style="width:172px">
        <span class="label">Тип жилья</span>
        <span class="field-v">{I("home")}Квартира{I("chev")}</span>
      </div><div class="sep"></div>
      <div class="cell" style="width:150px">
        <span class="label">Комнаты</span>
        <span class="field-v">2–3 комнаты{I("chev")}</span>
      </div><div class="sep"></div>
      <div class="cell" style="flex:1">
        <span class="label">Цена, ₸</span>
        <span class="field-v">25–80 млн ₸{I("chev")}</span>
      </div><div class="sep"></div>
      <div class="cell" style="width:170px">
        <span class="label">Экология</span>
        <span class="field-v" style="color:var(--teal)">{I("leaf")}Высокий{I("chev")}</span>
      </div>
      <a class="btn btn--primary btn--lg go" href="02_property_search.html">{I("search")}Найти жильё</a>
    </div>

    <div class="trust">
      <span class="tr-item">{I("shield")}Все объявления — со ссылкой на оригинал</span>
      <span class="tr-item">{I("phone")}Телефон продавца прямо в карточке</span>
      <span class="tr-item">{I("clock")}Данные обновлены сегодня, 09:40</span>
      <a class="tr-more" href="02_property_search.html">Расширенные фильтры{I("arrow")}</a>
    </div>
  </div></section>

  <section class="src-band"><div class="wrap">
    <div class="src-band-h">
      <span class="label">Собираем объявления из</span>
      <span class="xs">Qonys не публикует объявления — мы показываем данные источников и ведём на оригинал</span>
    </div>
    <div class="src-band-grid">{src_strip}</div>
  </div></section>

  <section class="sec-sm infra-sec"><div class="wrap">
    <div class="between" style="margin-bottom:26px">
      <div>
        <h2 class="h2">Поиск по инфраструктуре</h2>
        <p class="p" style="margin-top:8px;max-width:620px">Выберите, что должно быть рядом, и укажите
          максимальное расстояние. Остальное сделает Qonys.</p>
      </div>
      <a class="link-arrow" href="02_property_search.html">Настроить расстояния{I("arrow")}</a>
    </div>
    <div class="inf-grid">{tiles}</div>
  </div></section>

  <section class="sec env-sec"><div class="wrap">
    <div class="between" style="margin-bottom:24px">
      <div>
        <span class="label" style="color:var(--teal)">Экология и трафик</span>
        <h2 class="h2" style="margin-top:10px">Что вокруг дома — видно до просмотра</h2>
      </div>
      <span class="demo-tag">{I("alert")}Демо-данные</span>
    </div>
    <div class="env-grid">
      <div class="env-card">
        <div class="between" style="align-items:flex-start">
          <div>
            <div class="h4">Экологическая чистота района</div>
            <p class="sm" style="margin-top:4px">Три уровня вместо произвольной оценки</p>
          </div>
          {I("leaf", "env-ico")}
        </div>
        <div class="env-rows">{env_rows}</div>
        <div class="note" style="margin-top:16px">{I("info")}
          <span>Уровень определяется по данным о качестве воздуха, промышленных объектах и озеленении.
          Если данных по району нет — показываем «Недостаточно данных» и не ставим оценку.</span></div>
      </div>

      <div class="env-card">
        <div class="between" style="align-items:flex-start">
          <div>
            <div class="h4">Загруженность дорог</div>
            <p class="sm" style="margin-top:4px">Зависит от времени суток</p>
          </div>
          {I("car", "env-ico")}
        </div>
        <div class="tr-top">
          <div><span class="tr-num num">6</span><span class="tr-of">/ 10</span>
            <div class="pill pill--mid" style="margin-top:8px">{I("car")}Средний уровень</div></div>
          <div class="tr-meta">
            <div><span class="dim">Замер</span><b>12.11.2026, 09:40</b></div>
            <div><span class="dim">Утро</span><b>6 баллов</b></div>
            <div><span class="dim">Вечер</span><b>8 баллов</b></div>
          </div>
        </div>
        <div class="t-chart" style="margin-top:14px">{tbars}</div>
        <div class="t-labels">{tlabels}</div>
        <div class="note" style="margin-top:14px">{I("alert")}
          <span>Сейчас показаны тестовые значения: Yandex Traffic API не подключён к демо-сборке.
          В продукте уровень обновляется каждые 15 минут.</span></div>
      </div>
    </div>
  </div></section>

  <section class="sec-sm"><div class="wrap">
    <div class="between" style="margin-bottom:24px">
      <div><h2 class="h2">Объекты недели</h2>
        <p class="p" style="margin-top:8px">Отобраны по экологии района, трафику и состоянию дома</p></div>
      <a class="link-arrow" href="03_search_results.html">Все объявления{I("arrow")}</a>
    </div>
    <div class="grid3">{pcard(L[0])}{pcard(L[1])}{pcard(L[2])}</div>
  </div></section>

  <section class="sec-sm cities-sec"><div class="wrap">
    <div class="between" style="margin-bottom:24px">
      <h2 class="h2">Популярные города</h2>
      <a class="link-arrow" href="#">Все города{I("arrow")}</a>
    </div>
    <div class="cities">{city_html}</div>
  </div></section>

  <section class="cta"><div class="wrap between">
    <div>
      <h2 class="h2" style="color:#fff;max-width:640px">Мы не продаём недвижимость.<br>Мы помогаем её выбрать.</h2>
      <p style="margin-top:10px;color:#B9C8DC;font-size:15px;max-width:560px">
        Каждое объявление ведёт на первоисточник, контакты принадлежат продавцу, а экология и трафик
        рассчитаны по открытым данным — без выдуманных цифр.</p>
    </div>
    <div class="row gap-12">
      <a class="btn btn--ghost btn--lg" href="#" style="background:transparent;border-color:rgba(255,255,255,.28);color:#fff">Как это работает</a>
      <a class="btn btn--accent btn--lg" href="02_property_search.html">Открыть расширенные фильтры</a>
    </div>
  </div></section>
</main>''' + data_bar() + footer()

    css = '''
    .hero{padding:56px 0 0;background:var(--bg)}
    .hero-grid{display:grid;grid-template-columns:1fr 552px;gap:52px;align-items:center}
    .eyebrow{display:inline-flex;align-items:center;gap:8px;height:30px;padding:0 12px;border-radius:8px;
      background:#fff;border:1px solid var(--line);font-size:12px;font-weight:600;color:#4C5A70}
    .eyebrow .dot{width:6px;height:6px;border-radius:50%;background:var(--teal)}
    .display{margin-top:22px;font-size:47px;line-height:1.1;letter-spacing:-.024em}
    .accent{color:var(--teal)}
    .hero-p{margin-top:20px;font-size:16px;line-height:1.65;color:#5A6779;max-width:520px}
    .hero-stats{display:flex;align-items:center;gap:24px;margin-top:30px}
    .v-d{width:1px;height:34px;background:var(--line-2)}
    .hero-r{position:relative}
    .hero-photo{height:474px;border-radius:var(--r-xl);overflow:hidden;background:#DDE3EB}
    .hero-photo img{width:100%;height:100%;object-fit:cover;object-position:50% 42%}
    .hero-float{position:absolute;left:-52px;bottom:-26px;width:284px;background:#fff;border-radius:16px;
      box-shadow:var(--sh-3);padding:16px 18px}
    .hf-top{display:flex;align-items:center;justify-content:space-between}
    .hf-t{font-size:12px;font-weight:600;color:var(--muted)}
    .hf-mid{margin-top:12px;display:flex;flex-direction:column;gap:7px}
    .hf-mid div{display:flex;justify-content:space-between;gap:10px;font-size:12px;color:var(--muted)}
    .hf-mid b{color:var(--navy);font-weight:600}
    .hf-foot{margin-top:12px;padding-top:11px;border-top:1px solid var(--line);display:flex;gap:6px;
      align-items:center;font-size:11px;color:var(--muted)}
    .hf-foot svg{width:13px;height:13px;color:var(--muted-2)}
    .hero-cap{position:absolute;right:16px;top:16px;height:30px;padding:0 11px;border-radius:8px;
      background:rgba(255,255,255,.93);display:flex;align-items:center;gap:6px;font-size:12px;font-weight:600;color:var(--navy)}
    .hero-cap svg{width:14px;height:14px;color:var(--teal)}
    .searchbar{margin-top:56px}
    .trust{display:flex;align-items:center;gap:26px;padding:20px 4px 0}
    .tr-item{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--muted)}
    .tr-item svg{width:15px;height:15px;color:var(--muted-2)}
    .tr-more{margin-left:auto;display:flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;color:var(--blue)}
    .tr-more svg{width:14px;height:14px}
    .src-band{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line);
      padding:22px 0;margin-top:52px}
    .src-band-h{display:flex;align-items:baseline;gap:14px}
    .src-band-h .xs{color:var(--muted-2)}
    .src-band-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:16px}
    .src-cell{display:flex;align-items:center;gap:10px}
    .src-cell b{display:block;font-size:13.5px;font-weight:600;color:var(--navy)}
    .src-cell span{display:block;font-size:11px;color:var(--muted);margin-top:1px}
    .infra-sec{padding-top:56px;padding-bottom:56px}
    .inf-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:12px}
    .inf-tile{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px 14px 16px;
      display:flex;flex-direction:column;gap:10px;box-shadow:var(--sh-1);min-height:132px}
    .inf-tile-ic{width:38px;height:38px;border-radius:10px;background:#F1F5F9;display:flex;align-items:center;justify-content:center}
    .inf-tile-ic svg{width:19px;height:19px;color:var(--blue)}
    .inf-tile:nth-child(3) .inf-tile-ic svg,.inf-tile:nth-child(7) .inf-tile-ic svg{color:var(--teal)}
    .inf-tile-n{font-size:13.5px;font-weight:600;color:var(--navy);line-height:1.25}
    .inf-tile-d{font-size:11.5px;color:var(--muted);margin-top:auto}
    .env-sec{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
    .env-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}
    .env-card{border:1px solid var(--line);border-radius:16px;padding:22px;background:#fff}
    .env-ico{width:38px;height:38px;padding:9px;border-radius:10px;background:#F1F5F9;color:#5A6A80}
    .env-rows{margin-top:18px;display:flex;flex-direction:column;gap:12px}
    .lvl{display:flex;align-items:center;gap:12px}
    .lvl-d{font-size:12px;color:#5A6779;line-height:1.4}
    .tr-top{display:flex;align-items:flex-start;justify-content:space-between;margin-top:16px}
    .tr-num{font-family:var(--display);font-size:40px;font-weight:700;letter-spacing:-.03em;color:var(--navy);line-height:1}
    .tr-of{font-size:14px;color:var(--muted);margin-left:2px}
    .tr-meta{display:flex;flex-direction:column;gap:5px;font-size:11.5px}
    .tr-meta div{display:flex;gap:10px;justify-content:space-between;min-width:160px}
    .tr-meta b{color:var(--navy);font-weight:600}
    .t-chart{display:flex;align-items:flex-end;gap:5px;height:56px}
    .t-chart i{flex:1;background:#E3E9F0;border-radius:3px;display:block}
    .t-chart i.on{background:var(--navy)}
    .t-labels{display:flex;gap:5px;margin-top:6px}
    .t-labels span{flex:1;text-align:center;font-size:9.5px;color:var(--muted-2)}
    .grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
    .cities{display:grid;grid-template-columns:repeat(4,1fr);gap:18px}
    .city{position:relative;border-radius:16px;overflow:hidden;background:#DDE3EB;height:230px;display:block}
    .city .photo{position:absolute;inset:0}
    .city .photo:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(23,43,77,0) 38%,rgba(23,43,77,.78) 100%)}
    .city-b{position:absolute;left:18px;right:18px;bottom:16px;z-index:2;color:#fff}
    .city-n{font-family:var(--display);font-size:20px;font-weight:700;letter-spacing:-.01em}
    .city-m{font-size:12px;color:#D5DEEA;margin-top:3px}
    .city--all{background:var(--navy);display:flex;align-items:center;color:#fff}
    .city--all .city-all-b{padding:24px;position:relative;z-index:2}
    .city-all-arr{position:absolute;right:18px;bottom:16px;width:32px;height:32px;border-radius:9px;
      background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:center}
    .city-all-arr svg{width:15px;height:15px;color:#fff}
    .cta{background:var(--navy);padding:52px 0}
    '''
    return page("01_homepage.html", "Qonys — главная", body, css)

# ---------------------------------------------------------------- 02 SEARCH
def search():
    def acc(title, summary, body_html, closed=False):
        return f'''<div class="acc{' is-closed' if closed else ''}">
          <div class="acc-h">{title}<span class="sum">{summary}</span>{I("chev")}</div>
          <div class="acc-b">{body_html}</div></div>'''

    types = [("Квартира", True), ("Дом", False), ("Коттедж", False), ("Таунхаус", False),
             ("Участок", False), ("Коммерческая", False)]
    type_chips = "".join(f'<span class="chip chip--sm{" chip--on" if on else ""}">{n}</span>' for n, on in types)
    deal_chips = "".join(f'<span class="chip chip--sm{" chip--on" if i==0 else ""}">{n}</span>'
                         for i, n in enumerate(["Купить", "Аренда, долго", "Аренда, коротко"]))
    rooms = "".join(f'<span class="chip chip--sm{" chip--on" if r in ("2","3") else ""}">{r}</span>'
                    for r in ["1", "2", "3", "4", "5+"])
    districts = "".join(
        f'<label class="check"><span class="box{" on" if on else ""}">{I("check") if on else ""}</span>{n}'
        f'<span class="count num">{c}</span></label>'
        for n, c, on in [("Бостандыкский", "412", True), ("Медеуский", "286", True),
                         ("Алмалинский", "341", False), ("Ауэзовский", "198", False)])
    env_boxes = "".join(f'''<label class="check"><span class="box{" on" if on else ""}">
        {I("check") if on else ""}</span>
        <span class="pill pill--{k}" style="height:22px;font-size:11px">{n}</span>
        <span class="count num">{c}</span></label>'''
        for n, k, c, on in [("Высокий", "hi", "3 420", True), ("Средний", "mid", "5 180", False),
                            ("Низкий", "low", "1 240", False), ("Нет данных", "na", "640", False)])
    tr_boxes = "".join(f'''<label class="check"><span class="box{" on" if on else ""}">
        {I("check") if on else ""}</span>
        <span class="pill pill--{k}" style="height:22px;font-size:11px">{n}</span>
        <span class="count num">{c}</span></label>'''
        for n, k, c, on in [("Низкий", "tr-low", "2 940", True), ("Средний", "tr-mid", "6 310", False),
                            ("Высокий", "tr-high", "3 030", False)])
    infra_rows = "".join(f'''<div class="inf-row"><span class="inf-ico">{I(ic)}</span><span class="nm">{nm}</span>
        <span class="inf-sel{' off' if not on else ''}">{v}{I("chev")}</span></div>'''
        for (ic, nm, _), v, on in zip(INFRA, ["до 1 км", "до 700 м", "до 500 м", "до 500 м", "любое", "до 300 м", "любое"],
                                      [True, True, True, True, False, True, False]))
    src_boxes = "".join(f'''<label class="check">
        <span class="box on">{I("check")}</span>
        <span class="src-mark src-mark--{s["cls"]}">{s["mark"]}</span>
        <span style="font-size:12.5px">{s["name"]}</span><span class="count num">{c}</span></label>'''
        for s, c in zip(SOURCES.values(), ["6 240", "3 180", "2 460", "600"]))
    seller_boxes = "".join(f'<span class="chip chip--sm{" chip--on" if i<2 else ""}">{n}</span>'
                           for i, n in enumerate(["Частное лицо", "Агентство", "Застройщик"]))
    house_type = "".join(f'<span class="chip chip--sm{" chip--on" if n=="Монолит" else ""}">{n}</span>'
                         for n in ["Монолит", "Кирпич", "Панель", "Блок"])
    cond = "".join(f'<span class="chip chip--sm{" chip--on" if i==0 else ""}">{n}</span>'
                   for i, n in enumerate(["Хорошее", "Без отделки", "Требует ремонта"]))
    amens = "".join(f'<span class="chip chip--sm{" chip--on" if on else ""}">{n}</span>'
                    for n, on in [("Балкон", True), ("Лоджия", False), ("Мебель", True),
                                  ("Паркинг", True), ("Лифт", True), ("Санузел раздельный", False)])

    body = nav("buy") + f'''
<main>
<div class="page-head"><div class="wrap">
  <div class="breadcrumb"><a href="01_homepage.html">Главная</a>{I("chev")}<span>Алматы</span>{I("chev")}<b>Расширенные фильтры</b></div>
  <div class="between" style="margin-top:14px">
    <div>
      <h1 class="h1">Квартиры в Алматы</h1>
      <p class="p" style="margin-top:8px">Фильтры по критериям krisha.kz + экология и трафик Qonys.
        Найдено <b class="num" style="color:var(--navy)">1 284</b> объявления из 4 источников.</p>
    </div>
    <div class="row gap-12">
      <a class="btn btn--ghost" href="04_interactive_map.html">{I("layers")}На карте</a>
      <a class="btn btn--primary" href="03_search_results.html">{I("search")}Показать 1 284</a>
    </div>
  </div>
</div></div>

<div class="wrap search-layout">
  <aside class="side">
    <div class="side-card">
      <div class="side-top">
        <span class="h4" style="font-size:15px">Фильтры</span>
        <span class="xs">6 активно</span>
        <button class="src-link" style="margin-left:auto">Сбросить</button>
      </div>

      {acc("Тип сделки", "Купить", f'<div class="chipset">{deal_chips}</div>')}
      {acc("Тип недвижимости", "Квартира", f'<div class="chipset">{type_chips}</div>')}

      {acc("Цена", "25–80 млн ₸", f"""
        <div class="two">
          <div class="mini-input num">от 25 000 000</div>
          <div class="mini-input num">до 80 000 000</div>
        </div>
        <div class="row gap-8" style="margin-top:10px">
          <span class="chip chip--sm chip--on">₸</span><span class="chip chip--sm">$</span>
          <span class="chip chip--sm">за м²</span>
          <span class="xs" style="margin-left:auto">700–900 тыс ₸/м²</span>
        </div>""")}

      {acc("Локация", "2 района", f"""
        <div class="mini-input" style="margin-bottom:8px">{I("pin")}Алматы{I("chev")}</div>
        {districts}
        <div class="two" style="margin-top:10px">
          <div class="mini-input is-empty">Микрорайон</div>
          <div class="mini-input is-empty">Улица</div>
        </div>
        <div class="mini-input is-empty" style="margin-top:8px">{I("target")}Ориентир: школа, парк, ТЦ</div>""")}

      {acc("Экологическая чистота", "Высокий", f'<div>{env_boxes}</div>' +
          f'<div class="note" style="margin-top:10px">{I("info")}<span>Уровень считается по данным о воздухе, '
          f'промышленности и озеленении. Без данных — «Недостаточно данных».</span></div>')}

      {acc("Загруженность дорог", "Низкий", f'<div>{tr_boxes}</div>' +
          f'<div class="note" style="margin-top:10px">{I("clock")}<span>Уровень зависит от времени суток. '
          f'Сейчас — утро, 09:40.</span></div>')}

      {acc("Комнаты и площадь", "2–3", f"""
        <div class="chipset" style="margin-bottom:10px">{rooms}</div>
        <div class="two"><div class="mini-input num">40 м²</div><div class="mini-input num">110 м²</div></div>
        <div class="two" style="margin-top:8px"><div class="mini-input num">кухня от 8 м²</div>
        <div class="mini-input is-empty">площадь участка</div></div>""", True)}

      {acc("Дом", "5–12 этаж, монолит", f"""
        <div class="two"><div class="mini-input num">этаж 5</div><div class="mini-input num">12</div></div>
        <div class="two" style="margin-top:8px"><div class="mini-input num">этажность 9</div>
        <div class="mini-input num">25</div></div>
        <div class="label" style="margin:12px 0 7px">Материал</div>
        <div class="chipset">{house_type}</div>
        <div class="two" style="margin-top:8px"><div class="mini-input num">год от 2015</div>
        <div class="mini-input num">2026</div></div>
        <div class="label" style="margin:12px 0 7px">Состояние</div>
        <div class="chipset">{cond}</div>""", True)}

      {acc("Удобства", "3 выбрано", f'<div class="chipset">{amens}</div>', True)}
      {acc("Продавец", "Частное лицо, агентство", f'<div class="chipset">{seller_boxes}</div>', True)}
      {acc("Инфраструктура рядом", "3 условия", f"<div>{infra_rows}</div>", True)}
      {acc("Источник объявления", "4 источника", f"<div>{src_boxes}</div>", True)}
    </div>
  </aside>

  <div class="results">
    <div class="res-top">
      <div class="row gap-8" style="flex-wrap:wrap">
        <span class="chip chip--on">{I("key")}Купить<span class="x">{I("x")}</span></span>
        <span class="chip chip--on">{I("home")}Квартира<span class="x">{I("x")}</span></span>
        <span class="chip chip--on">{I("leaf")}Экология: высокий<span class="x">{I("x")}</span></span>
        <span class="chip chip--on" style="background:#EDF6EE;border-color:#CFE6D2;color:#2F7D3A">
          {I("car")}Трафик: низкий<span class="x">{I("x")}</span></span>
      </div>
      <div class="between" style="margin-top:14px">
        <span class="sm"><b class="num" style="color:var(--navy);font-size:15px">1 284</b> объекта подходят ·
          обновлено 09:40</span>
        <span class="src-badges-mini">
          {''.join(f'<span class="src-mark src-mark--{s["cls"]}" title="{s["name"]}">{s["mark"]}</span>' for s in SOURCES.values())}
          <span class="xs">4 источника</span>
        </span>
      </div>
    </div>

    <div class="grid2">{pcard(L[1], True)}{pcard(L[0], True)}{pcard(L[7], True)}{pcard(L[3], True)}</div>

    <div class="map-promo">
      <div class="mp-l">
        <span class="label" style="color:var(--teal)">Карта</span>
        <div class="h4" style="margin-top:8px">Экология и трафик на карте</div>
        <p class="sm" style="margin-top:6px;max-width:400px">Маркеры показывают уровень экологии района,
          отдельный слой — загруженность дорог.</p>
        <div class="mp-rows">
          <div><span class="pill pill--hi">{I("leaf")}Высокая экология</span><span class="num">412</span></div>
          <div><span class="pill pill--tr-low">{I("car")}Свободные дороги</span><span class="num">286</span></div>
          <div><span class="pill pill--soft">{I("school")}Школа до 1 км</span><span class="num">1 104</span></div>
          <div><span class="pill pill--soft">{I("kinder")}Садик до 700 м</span><span class="num">768</span></div>
        </div>
        <a class="btn btn--ghost btn--sm" style="margin-top:14px" href="04_interactive_map.html">{I("layers")}Открыть карту</a>
      </div>
      <div class="mp-map"><img src="../../assets/map/almaty-map.png" alt="">
        <div class="mp-pins">
          <span class="pin" style="left:26%;top:44%"><span class="b num">68,5 млн</span></span>
          <span class="pin" style="left:52%;top:62%"><span class="b num">42,3 млн</span></span>
          <span class="pin" style="left:74%;top:46%"><span class="b num hl">58,4 млн</span></span>
        </div>
      </div>
    </div>
  </div>
</div>
</main>''' + data_bar() + footer()

    css = '''
    .page-head{padding:30px 0 26px;background:#fff;border-bottom:1px solid var(--line)}
    .search-layout{display:flex;gap:28px;align-items:flex-start;padding:24px 0 56px}
    .results{flex:1;min-width:0}
    .side-top{display:flex;align-items:center;gap:8px;padding:14px 18px 12px;border-bottom:1px solid var(--line)}
    .res-top{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;box-shadow:var(--sh-1)}
    .grid2{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}
    .grid2 .pcard .photo{height:236px}
    .src-badges-mini{display:flex;align-items:center;gap:6px}
    .src-badges-mini .xs{margin-left:2px}
    .map-promo{margin-top:20px;display:grid;grid-template-columns:1fr 420px;background:#fff;
      border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:var(--sh-1)}
    .mp-l{padding:26px 28px}
    .mp-map{position:relative;height:376px;overflow:hidden;background:#E9E5DE}
    .mp-map img{width:100%;height:100%;object-fit:cover;filter:saturate(.95)}
    .mp-pins .pin .b{height:26px;font-size:11.5px;padding:0 7px}
    .mp-rows{margin-top:16px;display:flex;flex-direction:column;gap:9px}
    .mp-rows div{display:flex;align-items:center;justify-content:space-between;font-size:12px;
      padding-bottom:8px;border-bottom:1px solid var(--line)}
    .mp-rows div:last-child{border-bottom:0;padding-bottom:0}
    .mp-rows .num{font-weight:700;color:var(--navy)}
    .side-card .acc:first-of-type{border-top:1px solid var(--line)}
    '''
    return page("02_property_search.html", "Qonys — расширенные фильтры", body, css)

# ---------------------------------------------------------------- 03 RESULTS
def results():
    sorts = [("Сначала релевантные", False), ("Цена ↑", False), ("Цена ↓", False),
             ("Площадь ↓", False), ("Новые", False), ("Экология", True), ("Трафик", False)]
    sort_html = "".join(f'<span class="chip chip--sm{" chip--on" if on else ""}">{n}</span>' for n, on in sorts)
    chips = [("key", "Купить"), ("home", "Квартира"), ("leaf", "Экология: высокий"),
             ("car", "Трафик: низкий"), ("pin", "Алматы")]
    chip_html = "".join(f'<span class="chip chip--on">{I(i)}{n}<span class="x">{I("x")}</span></span>'
                        for i, n in chips)
    cards = "".join(pcard(p) for p in [L[1], L[0], L[7], L[3], L[5], L[6]])

    body = nav("buy") + f'''
<main>
<div class="res-head"><div class="wrap">
  <div class="breadcrumb"><a href="01_homepage.html">Главная</a>{I("chev")}<a href="02_property_search.html">Квартиры</a>{I("chev")}<b>Алматы</b></div>
  <div class="between" style="margin-top:16px;align-items:flex-end">
    <div>
      <h1 class="h1">1 284 объявления в Алматы</h1>
      <p class="p" style="margin-top:8px">Собрано из 4 источников · телефоны продавцов доступны в карточках ·
        обновлено 12.11.2026, 09:40</p>
    </div>
    <div class="row gap-8">
      <span class="viewtog" style="width:auto">
        <b style="width:38px">{I("grid")}</b>
        <a href="04_interactive_map.html" style="width:38px;display:flex;align-items:center;justify-content:center;padding:9px">{I("list")}</a>
      </span>
      <a class="btn btn--ghost btn--sm" href="04_interactive_map.html">{I("layers")}Карта</a>
    </div>
  </div>
  <div class="row gap-8" style="margin-top:16px;flex-wrap:wrap">{chip_html}
    <a class="sm" href="02_property_search.html" style="color:var(--blue);font-weight:600;margin-left:4px">Изменить фильтры</a>
  </div>
</div></div>

<div class="wrap" style="padding:20px 0 56px">
  <div class="sortbar">
    <span class="label" style="margin-right:4px">Сортировка</span>
    {sort_html}
    <span class="sort-note">{I("info")}«Экология» и «Трафик» сортируют по уровню района</span>
  </div>

  <div class="grid3" style="margin-top:20px">{cards}</div>

  <div class="src-row">
    <span class="label">Источники в подборке</span>
    <div class="src-row-list">
      {''.join(f'''<div class="src-cell"><span class="src-mark src-mark--{s["cls"]}">{s["mark"]}</span>
        <b>{s["name"]}</b><span class="num xs">{c}</span></div>''' for s, c in zip(SOURCES.values(), ["412", "286", "498", "88"]))}
    </div>
    <span class="xs" style="margin-left:auto">Каждое объявление открывается на сайте-источнике</span>
  </div>

  <div class="res-foot">
    <span class="sm">Показано 6 из 1 284</span>
    <div class="pager" style="margin:0 auto">
      <span class="pg">{I("arrowL")}</span><span class="pg is-on">1</span><span class="pg">2</span>
      <span class="pg">3</span><span class="pg">…</span><span class="pg">214</span><span class="pg">{I("arrow")}</span>
    </div>
    <button class="btn btn--ghost btn--sm">{I("arrow")}Показать ещё 24</button>
  </div>
</div>
</main>''' + data_bar() + footer()

    css = '''
    .res-head{padding:26px 0 22px;background:#fff;border-bottom:1px solid var(--line)}
    .sortbar{display:flex;align-items:center;gap:7px;flex-wrap:wrap;background:#fff;border:1px solid var(--line);
      border-radius:14px;padding:12px 16px;box-shadow:var(--sh-1)}
    .sort-note{margin-left:auto;display:flex;align-items:center;gap:6px;font-size:11px;color:var(--muted)}
    .sort-note svg{width:13px;height:13px}
    .src-row{display:flex;align-items:center;gap:16px;margin-top:18px;background:#fff;border:1px solid var(--line);
      border-radius:14px;padding:14px 18px;box-shadow:var(--sh-1)}
    .src-row-list{display:flex;align-items:center;gap:22px}
    .src-row .src-cell b{font-size:12.5px;font-weight:600;color:var(--navy)}
    .grid3 .pcard .photo{height:214px}
    .res-foot{display:flex;align-items:center;gap:20px;margin-top:24px}
    .res-foot .btn{margin-left:auto}
    '''
    return page("03_search_results.html", "Qonys — результаты поиска", body, css)

# ---------------------------------------------------------------- 04 MAP
def map_screen():
    props = [(560, 372, "58,4 млн", True, "hi"), (700, 292, "51,9 млн", False, "hi"),
             (476, 296, "68,5 млн", False, "mid"), (862, 452, "42,3 млн", False, "low"),
             (612, 600, "44,6 млн", False, "na"), (768, 624, "74,2 млн", False, "mid")]
    pins = "".join(
        f'<div class="pin" style="left:{x}px;top:{y}px"><span class="b num{" hl" if hl else ""}">'
        f'<i class="pin-dot" style="background:{"#20A58A" if k=="hi" else "#B8802A" if k=="mid" else "#B4453C" if k=="low" else "#9AA5B4"}"></i>'
        f'{price}</span></div>' for x, y, price, hl, k in props)
    pois = [(452, 330, "school", "school"), (688, 318, "school", "school"), (500, 440, "kinder", "school"),
            (614, 328, "cart", "shop"), (530, 468, "pharmacy", "health"), (424, 452, "hospital", "health"),
            (660, 470, "tree", "park"), (576, 340, "bus", "bus"), (486, 386, "bus", "bus"),
            (700, 396, "shop", "shop"), (742, 540, "school", "school"), (930, 520, "cart", "shop")]
    poi_html = "".join(f'<div class="poi poi--{kind}" style="left:{x}px;top:{y}px">{I(ic)}</div>'
                       for x, y, ic, kind in pois)
    tbars = "".join(f'<i class="{"on" if i==9 else ""}" style="height:{v*6+8}px"></i>' for i, v in enumerate(T_CHART))

    body = nav("map") + f'''
<main class="map-page">
  <div class="map-top">
    <div class="mt-search"><span class="label">Где ищем</span>
      <span class="field-v">{I("pin")}Алматы, Медеуский р-н{I("chev")}</span></div>
    <div class="mt-cats">
      <span class="cat-chip on">{I("leaf")}Экология</span>
      <span class="cat-chip on">{I("car")}Пробки</span>
      <span class="cat-chip">{I("school")}Школы</span>
      <span class="cat-chip">{I("cart")}Магазины</span>
      <span class="cat-chip">{I("tree")}Парки</span>
      <span class="cat-chip">{I("bus")}Остановки</span>
    </div>
    <div class="mt-right">
      <span class="chip" style="height:34px;font-size:12.5px">{I("target")}Радиус 800 м{I("chev")}</span>
      <span class="chip chip--on" style="height:34px;font-size:12.5px">{I("layers")}Слои</span>
    </div>
  </div>

  <div class="map-shell" style="height:806px">
    <div class="map-canvas"><img src="../../assets/map/almaty-view.png" alt="Карта Алматы"></div>
    <div class="radius" style="left:560px;top:372px;width:324px;height:324px;background:rgba(32,165,138,.10);border:1.5px solid rgba(32,165,138,.55)"></div>
    <div class="radius" style="left:560px;top:372px;width:162px;height:162px;background:rgba(32,165,138,.08);border:1px dashed rgba(32,165,138,.45)"></div>
    {poi_html}
    {pins}

    <div class="map-demo">
      <span class="demo-tag">{I("alert")}Демо</span>
      <span>Карта OpenStreetMap. Yandex Maps API не подключён — слой «Пробки» и маркеры демонстрационные.</span>
    </div>

    <aside class="map-side">
      <div class="ms-head">
        <div class="between"><span class="h4" style="font-size:15px">Фильтры</span><span class="xs">1 284</span></div>
        <div class="field-box" style="height:38px;margin-top:12px">{I("search")}<input placeholder="Район, улица, ЖК" readonly></div>
      </div>
      <div class="ms-body">
        <div class="ms-grp">
          <span class="label">Цена, ₸</span>
          <div class="rangebar" style="margin-top:14px"><span class="fill"></span>
            <span class="knob" style="left:0"></span><span class="knob" style="right:30%"></span></div>
          <div class="range-val"><span class="v num">25 млн</span><span class="v num">78 млн</span></div>
        </div>
        <div class="ms-grp">
          <span class="label">Экология района</span>
          <div class="row gap-6" style="margin-top:9px;flex-wrap:wrap">
            <span class="pill pill--hi">Высокий</span><span class="pill pill--mid">Средний</span>
            <span class="pill pill--low">Низкий</span>
          </div>
        </div>
        <div class="ms-grp">
          <span class="label">Загруженность дорог</span>
          <div class="row gap-6" style="margin-top:9px;flex-wrap:wrap">
            <span class="pill pill--tr-low">Низкий</span><span class="pill pill--tr-mid">Средний</span>
            <span class="pill pill--tr-high">Высокий</span>
          </div>
        </div>
        <div class="ms-grp" style="border-bottom:0">
          <span class="label">Источник</span>
          <div style="margin-top:8px">
            {''.join(f'<label class="check"><span class="box on">{I("check")}</span><span class="src-mark src-mark--{s["cls"]}">{s["mark"]}</span><span style="font-size:12px">{s["name"]}</span></label>' for s in SOURCES.values())}
          </div>
        </div>
      </div>
    </aside>

    <div class="map-ctrl">
      <div>{I("plus")}</div><div>{I("minus")}</div>
      <div style="border-top:1px solid var(--line)">{I("target")}</div><div>{I("expand")}</div>
    </div>

    <div class="traffic-panel">
      <div class="tp-h"><span class="label">Пробки сейчас</span><span class="demo-tag">демо</span></div>
      <div class="tp-row"><span class="tp-num num">6</span><span class="tp-of">/ 10</span>
        <span class="pill pill--mid" style="margin-left:auto">{I("car")}Средний</span></div>
      <div class="t-chart" style="height:40px;margin-top:10px">{tbars}</div>
      <div class="tp-foot">{I("clock")}Обновлено 09:40 · зависит от времени суток</div>
      <div class="tp-legend"><i style="background:#20A58A"></i>высокая<i style="background:#B8802A"></i>средняя
        <i style="background:#B4453C"></i>низкая<i style="background:#9AA5B4"></i>нет данных</div>
    </div>


    <div class="map-card">
      <div class="mc-photo"><img src="../../assets/photos/int-01.jpg" alt="">
        <span class="mc-price num">58 400 000 ₸</span>
        <button class="fav">{I("heart")}</button>
      </div>
      <div class="mc-body">
        <div class="between" style="align-items:flex-start">
          <div>
            <div class="h4" style="font-size:16px">2-комнатная, 66 м²</div>
            <div class="sm" style="margin-top:3px">Алматы, ул. Достык, 210</div>
          </div>
          {score(BY["p07"])}
        </div>
        <div class="mc-badges" style="margin-top:10px">{env_pill(BY["p07"])}{tr_pill(BY["p07"])}</div>
        <div class="mc-seller">{I("phone")}Данияр Ахметов · <a class="src-link" href="tel:+7727">+7 727 ••• 11 40</a></div>
        <div class="row gap-8" style="margin-top:10px">
          <a class="btn btn--primary btn--sm" href="05_property_details.html" style="flex:1">Смотреть объект</a>
          {src_badge(BY["p07"])}
        </div>
      </div>
    </div>

    <div class="map-count">Показано <b class="num">24</b> из 1 284 · область карты</div>
    <div class="map-attr">© OpenStreetMap contributors</div>
  </div>
</main>''' + data_bar()

    css = '''
    body{background:#E9E5DE}
    .map-page{background:#E9E5DE}
    .map-top{height:62px;background:#fff;border-bottom:1px solid var(--line);display:flex;align-items:center;
      gap:14px;padding:0 16px;position:relative;z-index:20}
    .mt-search{display:flex;flex-direction:column;gap:3px;padding-right:14px;border-right:1px solid var(--line);min-width:210px}
    .mt-search .label{font-size:10px}
    .mt-cats{display:flex;align-items:center;gap:7px}
    .cat-chip{display:inline-flex;align-items:center;gap:5px;height:34px;padding:0 9px;border-radius:9px;
      border:1px solid var(--line-2);background:#fff;font-size:12px;font-weight:500;color:#3E4C61;white-space:nowrap}
    .cat-chip svg{width:14px;height:14px;color:var(--muted)}
    .cat-chip.on{background:var(--navy);border-color:var(--navy);color:#fff}
    .cat-chip.on svg{color:#A9BCD4}
    .mt-right{margin-left:auto;display:flex;gap:7px}
    .map-side{position:absolute;left:18px;top:18px;width:280px;background:#fff;border-radius:16px;
      box-shadow:var(--sh-3);overflow:hidden;z-index:10}
    .ms-head{padding:13px 16px;border-bottom:1px solid var(--line)}
    .ms-body{padding:0 16px}
    .ms-grp{padding:12px 0;border-bottom:1px solid var(--line)}
    .ms-grp .rangebar{margin:0 2px}
    .ms-grp .range-val{margin-top:10px}
    .ms-grp .check{padding:4px 0}
    .map-demo{position:absolute;left:328px;top:16px;display:flex;align-items:center;gap:8px;
      background:rgba(255,255,255,.97);border:1px solid #F0DDB4;border-radius:9px;padding:7px 12px;
      font-size:11px;color:#6B5A38;box-shadow:var(--sh-2);z-index:11;max-width:520px}
    .traffic-panel{position:absolute;left:318px;bottom:18px;width:288px;background:#fff;border-radius:14px;
      box-shadow:var(--sh-3);padding:14px 16px;z-index:10}
    .tp-h{display:flex;align-items:center;justify-content:space-between}
    .tp-row{display:flex;align-items:baseline;gap:4px;margin-top:8px}
    .tp-num{font-family:var(--display);font-size:30px;font-weight:700;letter-spacing:-.02em;color:var(--navy);line-height:1}
    .tp-of{font-size:12px;color:var(--muted)}
    .tp-foot{display:flex;align-items:center;gap:6px;font-size:10.5px;color:var(--muted);margin-top:10px;
      padding-top:9px;border-top:1px solid var(--line)}
    .tp-foot svg{width:12px;height:12px}
    .tp-legend{display:flex;align-items:center;gap:5px;font-size:9.5px;color:var(--muted);margin-top:7px}
    .tp-legend i{width:6px;height:6px;border-radius:50%;display:inline-block;margin-left:5px}
    .tp-legend i:first-child{margin-left:0}
    .map-legend{position:absolute;left:18px;bottom:16px;background:#fff;border-radius:10px;box-shadow:var(--sh-2);
      padding:9px 12px;display:flex;gap:13px;z-index:10}
    .map-legend span{display:flex;align-items:center;gap:5px;font-size:10.5px;color:#4A576B}
    .map-legend i{width:8px;height:8px;border-radius:50%;display:block}
    .map-card{position:absolute;right:18px;bottom:18px;width:352px;background:#fff;border-radius:16px;
      box-shadow:var(--sh-3);overflow:hidden;z-index:10}
    .mc-photo{height:136px;position:relative;overflow:hidden;background:#DDE3EB}
    .mc-photo img{width:100%;height:100%;object-fit:cover}
    .mc-price{position:absolute;left:12px;bottom:12px;height:28px;padding:0 9px;border-radius:7px;
      background:rgba(23,43,77,.92);color:#fff;font-size:13px;font-weight:600;display:flex;align-items:center}
    .mc-photo .fav{position:absolute;right:12px;top:12px;width:30px;height:30px;border-radius:8px;
      background:rgba(255,255,255,.94);display:flex;align-items:center;justify-content:center}
    .mc-photo .fav svg{width:15px;height:15px;color:#5C6A80}
    .mc-body{padding:13px 15px 15px}
    .mc-badges{display:flex;gap:6px;flex-wrap:wrap}
    .mc-seller{display:flex;align-items:center;gap:6px;margin-top:9px;font-size:11.5px;color:var(--muted)}
    .mc-seller svg{width:13px;height:13px;color:var(--teal)}
    .mc-seller a{font-weight:600}
    .pin-dot{width:6px;height:6px;border-radius:50%;display:inline-block;margin-right:4px}
    .map-count{position:absolute;left:50%;bottom:54px;transform:translateX(-50%);height:30px;padding:0 12px;
      border-radius:8px;background:rgba(255,255,255,.96);box-shadow:var(--sh-2);display:block;line-height:30px;
      white-space:nowrap;font-size:11.5px;color:#4A576B;z-index:9}
    .map-attr{position:absolute;right:380px;bottom:6px;font-size:10px;color:#5E6A7A;background:rgba(255,255,255,.8);
      padding:2px 6px;border-radius:4px;z-index:9}
    '''
    return page("04_interactive_map.html", "Qonys — карта", body, css)