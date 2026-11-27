# -*- coding: utf-8 -*-
"""Qonys — design overview contact sheet."""
import os
ROOT = "/home/nurkatleta/Hackathons/MyProject"
SCREENS = [
    ("01", "Главная", "поиск, источники, инфраструктура, экология и трафик", "01_homepage.png"),
    ("02", "Поиск квартир", "расширенные фильтры krisha.kz + экология и трафик", "02_property_search.png"),
    ("03", "Результаты", "телефон под фото, источник, экология, трафик, сортировка", "03_search_results.png"),
    ("04", "Карта", "маркеры, слои, панель пробок, карточка объекта", "04_interactive_map.png"),
    ("05", "Объект", "первоисточник, характеристики, продавец, экология, трафик", "05_property_details.png"),
    ("06", "Сравнение", "3 объекта: цена, источник, телефон, экология, трафик", "06_property_comparison.png"),
    ("07", "Вход", "вход и регистрация, телефон, пароль", "07_authentication.png"),
    ("08", "Избранное", "сохранённые объекты, источник, сравнение, подписка", "08_favorites.png"),
]

cards = ""
for num, name, desc, img in SCREENS:
    cards += f'''
    <figure class="cell">
      <div class="shot"><img src="../designs/{img}" alt="{name}">
        <span class="num">{num}</span></div>
      <figcaption><b>{name}</b><span>{desc}</span></figcaption>
    </figure>'''

palette = [("#172B4D", "Navy", "текст, навигация, кнопки"), ("#4776A8", "Blue", "ссылки, акценты"),
           ("#20A58A", "Teal", "оценка среды, успех"), ("#F5F7FA", "Background", "фон страниц"),
           ("#FFFFFF", "White", "карточки, панели"), ("#202B3C", "Ink", "основной текст"),
           ("#7B8798", "Muted", "вторичный текст")]
sw = "".join(f'''<div class="sw"><i style="background:{c}"></i>
      <b>{n}</b><span>{c.upper()}</span><span class="u">{u}</span></div>''' for c, n, u in palette)

html = f'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><title>Qonys — Design Overview</title>
<link rel="stylesheet" href="../qonys.css">
<style>
  body{{background:#EEF1F6;width:1440px}}
  .sheet{{width:1296px;margin:0 auto;padding:56px 0 56px}}
  .top{{display:flex;align-items:flex-end;justify-content:space-between;border-bottom:1px solid #DCE3EC;padding-bottom:26px}}
  .mark{{display:flex;align-items:center;gap:12px}}
  .mk{{width:44px;height:44px;border-radius:13px;background:var(--navy);position:relative}}
  .mk:after{{content:"";position:absolute;left:10px;bottom:10px;width:24px;height:24px;border-radius:50%;background:var(--teal)}}
  .mk:before{{content:"";position:absolute;left:10px;top:10px;width:16px;height:16px;background:var(--navy);border-radius:50%;z-index:2}}
  .mk i{{position:absolute;left:10px;top:10px;width:24px;height:24px;border-radius:50%;border:3px solid #fff;z-index:3;display:block}}
  h1{{font-family:var(--display);font-size:40px;line-height:1.1;letter-spacing:-.025em;color:var(--navy);font-weight:700;margin-top:20px}}
  .sub{{font-size:15px;color:#66748A;margin-top:10px;max-width:640px;line-height:1.55}}
  .meta{{text-align:right;font-size:12px;color:#7B8798;line-height:1.9}}
  .meta b{{color:var(--navy);font-weight:600}}
  .grid{{display:grid;grid-template-columns:1fr 1fr;gap:22px;margin-top:28px}}
  .cell{{background:#fff;border:1px solid #E1E7EF;border-radius:16px;overflow:hidden;box-shadow:0 2px 10px rgba(23,43,77,.05);margin:0}}
  .shot{{position:relative;height:520px;overflow:hidden;background:#F5F7FA;border-bottom:1px solid #EDF1F6;line-height:0}}
  .shot img{{width:100%;height:100%;object-fit:cover;object-position:top left;display:block}}
  .shot .num{{position:absolute;left:12px;top:12px;height:26px;min-width:32px;padding:0 8px;border-radius:7px;
    background:rgba(23,43,77,.92);color:#fff;font-size:11.5px;font-weight:700;display:flex;align-items:center;justify-content:center;
    letter-spacing:.04em}}
  figcaption{{padding:14px 16px 16px;display:flex;flex-direction:column;gap:3px}}
  figcaption b{{font-family:var(--display);font-size:16px;color:var(--navy);letter-spacing:-.01em}}
  figcaption span{{font-size:12.5px;color:#7B8798;line-height:1.45}}
  .foot{{margin-top:34px;display:grid;grid-template-columns:1fr 460px;gap:32px;align-items:start;
    border-top:1px solid #DCE3EC;padding-top:26px}}
  .foot h2{{font-family:var(--display);font-size:18px;color:var(--navy);letter-spacing:-.01em}}
  .sws{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:14px}}
  .sw{{display:flex;flex-direction:column;gap:2px}}
  .sw i{{height:38px;border-radius:8px;border:1px solid rgba(23,43,77,.08);display:block;margin-bottom:6px}}
  .sw b{{font-size:11.5px;color:var(--navy);font-weight:600}}
  .sw span{{font-size:10px;color:#8B96A8;letter-spacing:.02em}}
  .sw .u{{display:none}}
  .specs{{font-size:12px;color:#66748A;line-height:1.95}}
  .specs b{{color:var(--navy);font-weight:600}}
</style></head>
<body>
<div class="sheet">
  <div class="top">
    <div>
      <div class="mark"><span class="mk"><i></i></span>
        <div><div style="font-family:var(--display);font-size:22px;font-weight:700;color:var(--navy);letter-spacing:-.02em">Qonys</div>
          <div style="font-size:10px;letter-spacing:.14em;color:#8B96A8;font-weight:600">ҚОНЫС · ҚАЗАҚСТАН</div></div>
      </div>
      <h1>MVP UI Design Package</h1>
      <p class="sub">Агрегатор недвижимости Казахстана: объявления из krisha.kz, korter.kz, olx.kz и homsters.kz
        с телефоном продавца, экологией района и загруженностью дорог. Десктопные макеты 1440px, тенге.</p>
    </div>
    <div class="meta">
      <div><b>8 экранов</b> · 1440px reference</div>
      <div>Агрегатор: 4 источника</div>
      <div>Manrope + Inter</div>
      <div>Ноябрь 2026</div>
    </div>
  </div>

  <div class="grid">{cards}</div>

  <div class="foot">
    <div>
      <h2>Палитра</h2>
      <div class="sws">{sw}</div>
    </div>
    <div>
      <h2>Система</h2>
      <div class="specs" style="margin-top:12px">
        <div><b>Типографика:</b> Manrope 700 — заголовки, Inter 400/500/600 — интерфейс</div>
        <div><b>Радиусы:</b> 24 / 20 / 16 / 10 px · <b>Тени:</b> три уровня</div>
        <div><b>Компоненты:</b> карточка с телефоном под фото, бейдж источника, пилюли экологии и трафика, аккордеон фильтров</div>
        <div><b>Данные:</b> 9 демо-объявлений, 4 источника, Алматы и Астана, KZT</div>
        <div><b>Не подключено:</b> Yandex Maps / Traffic API, парсинг источников — интерфейс подготовлен, данные помечены</div>
      </div>
    </div>
  </div>
</div>
</body></html>'''
open(f"{ROOT}/src/overview.html", "w").write(html)
print("overview written")
