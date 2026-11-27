# -*- coding: utf-8 -*-
"""Qonys 2.0 — shared data model, atoms and chrome for all screens."""

# ---------------------------------------------------------------- sources
SOURCES = {
    "krisha":   dict(name="krisha.kz",   mark="K",   cls="krisha",
                     note="Крупнейшая база объявлений Казахстана"),
    "korter":   dict(name="korter.kz",   mark="Ko",  cls="korter",
                     note="Новостройки и агентская база"),
    "olx":      dict(name="olx.kz",      mark="OLX", cls="olx",
                     note="Частные объявления, контакты скрыты"),
    "homsters": dict(name="homsters.kz", mark="H",   cls="homsters",
                     note="Агентские объявления"),
}

# ---------------------------------------------------------------- listings
L = [
    dict(id="p01", img="p01.jpg", price="68 500 000", ppm="878 000", area="78", rooms="3",
         floor="5", floors="12", year="2021", house="Монолитный", cond="Хорошее",
         title="3-комнатная квартира, 78 м²",
         addr="Алматы, Бостандыкский р-н, ул. Ходжанова, 46", short="Бостандыкский р-н",
         source="krisha", sid="248913470", upd="12.11.2026, 09:40",
         seller=dict(name="Алия Нурланова", type="Частное лицо", agency=None,
                     phone="+7 701 ••• 42 18", phone_full=None, email=None, reveal=False),
         env="Высокий", env_key="hi", tr="Средний", tr_key="mid", score=92,
         why=["Школа 450 м", "Магазин 200 м", "Остановка 150 м"]),

    dict(id="p07", img="p07.jpg", price="58 400 000", ppm="885 000", area="66", rooms="2",
         floor="6", floors="10", year="2019", house="Монолитно-кирпичный", cond="Современный ремонт",
         title="2-комнатная квартира, 66 м²",
         addr="Алматы, Медеуский р-н, ул. Достык, 210", short="Медеуский р-н",
         source="korter", sid="KT-8812341", upd="12.11.2026, 08:15",
         seller=dict(name="Данияр Ахметов", type="Агентство", agency="Astana Realty",
                     phone="+7 727 ••• 11 40", phone_full=None, email=None, reveal=False),
         env="Высокий", env_key="hi", tr="Низкий", tr_key="tr-low", score=94,
         why=["Школа 380 м", "Парк 600 м", "Магазин 240 м"]),

    dict(id="p04", img="p04.jpg", price="74 200 000", ppm="883 000", area="84", rooms="3",
         floor="8", floors="16", year="2022", house="Монолитный", cond="Без отделки",
         title="3-комнатная квартира, 84 м²",
         addr="Астана, р-н Есиль, ул. Кабанбай батыра, 21", short="р-н Есиль",
         source="krisha", sid="249077112", upd="12.11.2026, 07:50",
         seller=dict(name="BAZIS-A", type="Застройщик", agency="BAZIS-A",
                     phone="+7 717 ••• 20 05", phone_full=None, email=None, reveal=False),
         env="Средний", env_key="mid", tr="Низкий", tr_key="tr-low", score=90,
         why=["Школа 620 м", "Магазин 300 м", "Остановка 210 м"]),

    dict(id="p03", img="p03.jpg", price="51 900 000", ppm="837 000", area="62", rooms="2",
         floor="4", floors="5", year="2012", house="Кирпичный", cond="Хорошее",
         title="2-комнатная квартира, 62 м²",
         addr="Алматы, Алмалинский р-н, ул. Кабанбай батыра, 128", short="Алмалинский р-н",
         source="olx", sid="ID 88213904", upd="11.11.2026, 18:20",
         seller=dict(name="Ержан", type="Частное лицо", agency=None,
                     phone=None, phone_full="+7 705 ••• 09 13", email=None, reveal=True),
         env="Средний", env_key="mid", tr="Высокий", tr_key="tr-high", score=85,
         why=["Школа 300 м", "Аптека 250 м", "Остановка 200 м"]),

    dict(id="p06", img="p06.jpg", price="24 700 000", ppm="650 000", area="38", rooms="1",
         floor="2", floors="5", year="1979", house="Панельный", cond="Требует ремонта",
         title="1-комнатная квартира, 38 м²",
         addr="Алматы, Жетысуский р-н, ул. Толе би, 187", short="Жетысуский р-н",
         source="olx", sid="ID 88190045", upd="11.11.2026, 16:05",
         seller=dict(name="Гульнар", type="Частное лицо", agency=None,
                     phone="+7 705 ••• 08 77", phone_full=None, email=None, reveal=False),
         env="Низкий", env_key="low", tr="Высокий", tr_key="tr-high", score=81,
         why=["Магазин 120 м", "Остановка 180 м", "Школа 750 м"]),

    dict(id="p02", img="p02.jpg", price="42 300 000", ppm="783 000", area="54", rooms="2",
         floor="7", floors="9", year="2020", house="Монолитный", cond="Хорошее",
         title="2-комнатная квартира, 54 м²",
         addr="Алматы, Бостандыкский р-н, ул. Рыскулова, 103", short="Бостандыкский р-н",
         source="homsters", sid="HM-449021", upd="12.11.2026, 09:10",
         seller=dict(name="Айгуль Смагулова", type="Агентство", agency="Qazaq Estate",
                     phone="+7 701 ••• 55 21", phone_full=None, email=None, reveal=False),
         env="Высокий", env_key="hi", tr="Средний", tr_key="mid", score=88,
         why=["Школа 700 м", "Магазин 350 м", "Парк 600 м"]),

    dict(id="p05", img="p05.jpg", price="96 800 000", ppm="864 000", area="112", rooms="4",
         floor="3", floors="9", year="2018", house="Монолитный", cond="Хорошее",
         title="4-комнатная квартира, 112 м²",
         addr="Алматы, Ауэзовский р-н, ул. Саина, 15", short="Ауэзовский р-н",
         source="krisha", sid="248760331", upd="12.11.2026, 06:40",
         seller=dict(name="Асель Жумабаева", type="Частное лицо", agency=None,
                     phone="+7 747 ••• 33 90", phone_full=None, email=None, reveal=False),
         env="Низкий", env_key="low", tr="Средний", tr_key="mid", score=79,
         why=["Школа 900 м", "Магазин 280 м", "Остановка 400 м"]),

    dict(id="p08", img="p08.jpg", price="71 900 000", ppm="782 000", area="92", rooms="3",
         floor="9", floors="14", year="2023", house="Монолитный", cond="Без отделки",
         title="3-комнатная квартира, 92 м²",
         addr="Алматы, Бостандыкский р-н, ул. Тимирязева, 42", short="Бостандыкский р-н",
         source="korter", sid="KT-880117", upd="12.11.2026, 09:25",
         seller=dict(name="Серик Оспанов", type="Агентство", agency="Korter Partner",
                     phone="+7 727 ••• 44 62", phone_full=None, email=None, reveal=False),
         env="Средний", env_key="mid", tr="Низкий", tr_key="tr-low", score=87,
         why=["Школа 540 м", "Магазин 190 м", "Парк 700 м"]),

    dict(id="p09", img="p09.jpg", price="44 600 000", ppm="796 000", area="56", rooms="2",
         floor="5", floors="7", year="2015", house="Кирпично-монолитный", cond="Хорошее",
         title="2-комнатная квартира, 56 м²",
         addr="Алматы, Алмалинский р-н, ул. Гоголя, 86", short="Алмалинский р-н",
         source="olx", sid="ID 88200117", upd="10.11.2026, 12:30",
         seller=dict(name="Марат", type="Частное лицо", agency=None,
                     phone=None, phone_full=None, email=None, reveal=False),
         env="Недостаточно данных", env_key="na", tr="Высокий", tr_key="tr-high", score=83,
         why=["Школа 480 м", "Аптека 300 м", "Остановка 260 м"]),
]
BY = {p["id"]: p for p in L}

INFRA = [("school", "Школы", "Школа №148 — 450 м"), ("kinder", "Детские сады", "Садик №62 — 280 м"),
         ("cart", "Магазины", "Magnum — 200 м"), ("pharmacy", "Аптеки", "Аптека — 350 м"),
         ("hospital", "Больницы", "ГКБ №12 — 1,2 км"), ("bus", "Остановки", "«Ходжанова» — 150 м"),
         ("tree", "Парки", "Парк «Сайран» — 800 м")]

SCORE_ROWS = [("Школы", 94), ("Детские сады", 88), ("Магазины", 96), ("Аптеки", 90),
              ("Медицина", 72), ("Транспорт", 95), ("Парки", 84)]

ENV_FACTORS = [("Качество воздуха (ИЗА)", "низкий", 88, "Среднегодовой ИЗА 4,2 — ниже нормы"),
               ("Промышленные объекты", "нет в радиусе 2 км", 92, "Ближайшее производство — 3,4 км"),
               ("Озеленение района", "34% площади", 84, "Парки и бульвары в 600 м"),
               ("Магистрали", "380 м до Аль-Фараби", 74, "Шум и выбросы от 6 полос")]
T_CHART = [3, 4, 6, 8, 7, 5, 4, 3, 5, 7, 8, 6]

# ---------------------------------------------------------------- icons
def I(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} aria-hidden="true"><use href="#i-{name}"/></svg>'

def src_of(p):
    return SOURCES[p["source"]]

def src_badge(p, link=False):
    s = src_of(p)
    name = f'<span class="src-name">{s["name"]}</span>'
    out = f'<span class="src-mark src-mark--{s["cls"]}">{s["mark"]}</span>{name}'
    if link:
        out += f'<a class="src-link" href="#">Открыть {I("ext")}</a>'
    return f'<span class="source">{out}</span>'

def seller_strip(p, compact=False):
    sl = p["seller"]
    if sl["phone"]:
        ph = f'<a class="phone-link" href="tel:{sl["phone"].replace(" ","")}">{I("phone")}{sl["phone"]}</a>'
    elif sl.get("reveal"):
        ph = (f'<span class="phone-link phone-link--na">{I("phone")}Номер скрыт</span>'
              f'<button class="reveal">Показать телефон</button>')
    else:
        ph = f'<span class="phone-link phone-link--na">{I("phone")}Не указано</span>'
    nm = "" if compact else f'<span class="seller-name-sm">{sl["name"]}</span>'
    return f'<div class="seller-strip">{ph}{nm}<span class="seller-type">{sl["type"]}</span></div>'

def env_pill(p, short=False):
    lbl = p["env"] if not short else p["env"].replace("Недостаточно данных", "Нет данных")
    return f'<span class="pill pill--{p["env_key"]}">{I("leaf")}Экология: {lbl.lower() if p["env_key"]!="na" else "н/д"}</span>'

def tr_pill(p, short=False):
    word = {"tr-low": "низкий", "mid": "средний", "tr-high": "высокий"}[p["tr_key"]]
    return f'<span class="pill pill--{p["tr_key"]}">{I("car")}Трафик: {word}</span>'

def score(p):
    c = "score" if p["score"] >= 85 else "score score--mid"
    return f'<span class="{c}"><i class="d"></i><b class="num">{p["score"]}</b><span class="of">/100</span></span>'

def rail(vals, cls=""):
    bars = "".join(f'<s class="{"f" if v>=70 else ""}" style="height:{max(4,round(v/100*18))}px"></s>' for v in vals)
    return f'<div class="rail {cls}">{bars}</div>'

# ---------------------------------------------------------------- card
def pcard(p, show_why=False):
    why = ""
    if show_why:
        why = '<div class="why">' + "".join(
            f'<span class="tag">{I("check")}{w}</span>' for w in p["why"]) + '</div>'
    return f'''
<article class="pcard">
  <div class="photo">
    <button class="fav">{I("heart")}</button>
    <img src="../../assets/photos/{p["img"]}" alt="{p["title"]}">
  </div>
  {seller_strip(p, compact=True)}
  <div class="body">
    <div class="price-row">
      <span class="amount num">{p["price"]} ₸</span>
      <span class="per xs num">{p["ppm"]} ₸/м²</span>
      {score(p)}
    </div>
    <div>
      <div class="title">{p["title"]}</div>
      <div class="addr">{I("pin")}<span>{p["addr"]}</span></div>
    </div>
    <div class="specs">
      <span>{I("home")}{p["rooms"]} комн.</span>
      <span>{I("area")}{p["area"]} м²</span>
      <span>{I("layers")}{p["floor"]}/{p["floors"]} эт.</span>
    </div>
    <div class="card-status">{env_pill(p)}{tr_pill(p)}</div>
    <div class="card-source">{src_badge(p)}<a class="src-link" href="#">Открыть оригинал{I("ext")}</a></div>
  </div>
</article>'''

# ---------------------------------------------------------------- chrome
def logo(dark=False):
    sub = ';color:#8FA2BE' if dark else ''
    return f'''<a class="logo{" logo--dark" if dark else ""}" href="01_homepage.html">
      <span class="logo-mark"><i></i></span>
      <span><span class="logo-word">Qonys</span><span class="logo-sub" style="display:block{sub}">Қоныс · Қазақстан</span></span>
    </a>'''

def nav(active="buy"):
    def link(key, label):
        return f'<a class="nav-link{" is-active" if active==key else ""}" href="#">{label}</a>'
    return f'''
<header class="nav"><div class="nav-in">
  {logo()}
  <nav class="nav-links">
    {link("buy","Купить")}
    {link("rent","Аренда")}
    {link("new","Новостройки")}
    {link("map","Карта")}
    {link("how","Как это работает")}
  </nav>
  <div class="nav-right">
    <button class="icon-btn" title="Избранное">{I("heart")}<span class="dot num">4</span></button>
    <button class="icon-btn" title="Сравнение">{I("scale")}<span class="dot num">3</span></button>
    <span class="nav-divider"></span>
    <a class="btn btn--primary" href="07_authentication.html">Войти</a>
  </div>
</div></header>'''

def data_bar():
    srcs = " · ".join(s["name"] for s in SOURCES.values())
    return f'''
<div class="data-bar"><div class="wrap">
  {I("info")}
  <span><b>Демо-набор:</b> {len(L)} объявлений из 4 источников · обновлено 12.11.2026, 09:40</span>
  <span class="sep-d"></span>
  <span>контакты и оценки демонстрационные · API не подключены</span>
  <span style="margin-left:auto;display:flex;align-items:center;gap:5px" class="src-link">Как мы собираем данные{I("arrow")}</span>
</div></div>'''

def footer():
    return f'''
<footer class="footer"><div class="wrap">
  <div class="cols">
    <div>
      {logo(True)}
      <p style="font-size:14px;line-height:1.6;color:#9FB1CB;margin-top:16px;max-width:310px">
        Поиск недвижимости Казахстана по объявлениям из открытых источников — с экологией,
        трафиком и инфраструктурой рядом.</p>
      <div class="row gap-8" style="margin-top:18px;flex-wrap:wrap">
        {''.join(f'<span class="tag" style="background:rgba(255,255,255,.08);color:#C7D3E4">{s["name"]}</span>' for s in SOURCES.values())}
      </div>
      <div class="row gap-12" style="margin-top:16px;color:#8FA2BE;font-size:13.5px">
        <span>hello@qonys.kz</span><span style="color:#3E5375">·</span><span>Алматы, пр. Аль-Фараби, 17</span>
      </div>
    </div>
    <div><h6>Покупателям</h6>
      <a href="#">Квартиры в Алматы</a><a href="#">Новостройки</a><a href="#">Дома и дачи</a>
      <a href="04_interactive_map.html">Поиск по карте</a><a href="#">Экология районов</a></div>
    <div><h6>Источники</h6>
      <a href="#">krisha.kz</a><a href="#">korter.kz</a><a href="#">olx.kz</a>
      <a href="#">homsters.kz</a><a href="#">Правила агрегации</a></div>
    <div><h6>Компания</h6>
      <a href="#">О Qonys</a><a href="#">Как работает оценка</a><a href="#">Контакты</a>
      <a href="#">Политика данных</a></div>
  </div>
  <div class="bottom">
    <span>© 2026 Qonys. Все права защищены. Qonys не является автором объявлений.</span>
    <span>Карта © OpenStreetMap · данные о трафике — демо</span>
  </div>
</div></footer>'''

def page(filename, title, body, extra_css=""):
    html = f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=1440">
<title>{title}</title>
<link rel="stylesheet" href="../qonys.css">
<style>{extra_css}</style>
<script src="../sprite.js"></script>
</head><body>
{body}
</body></html>'''
    open(f"/home/nurkatleta/Hackathons/MyProject/src/pages/{filename}", "w").write(html)
    return filename