# -*- coding: utf-8 -*-
"""Manifest of blog articles to build (tools/blog-posts/build_blog.py).

Each entry: slug, og_title, meta_desc, og_desc, img_alt, publication
dates (ISO for the page/sitemap, RFC for RSS), category link for the
author block, and the body file name (body_<slug>.html in this dir).
Already-built articles stay in the list for idempotent reruns; new
articles are appended.
"""

BASE = 'https://ipkorotkov.online'

ARTICLES = [
    {
        'slug': 'prodvizhenie-sajta-v-top-yandeksa',
        'og_title': 'Продвижение сайта в топ Яндекса: что реально работает',
        'meta_desc': ('Как продвинуть сайт в топ Яндекса: техническая основа, контент под запросы, '
                      'поведение посетителей. Что реально работает, а что — пустая трата денег.'),
        'og_desc': ('Что реально работает в продвижении сайта: техническая настройка, контент под '
                    'запросы, аналитика. Без обещаний топа за неделю.'),
        'img_alt': 'Продвижение сайта в поиске: рост позиций на графике',
        'date_pub_iso': '2026-12-07T04:00:00+03:00',
        'date_mod_iso': '2026-12-07T01:00:00+00:00',
        'date_pub_rss': 'Mon, 07 Dec 2026 04:00:00 +0300',
        'date_mod_rss': 'Mon, 07 Dec 2026 13:00:00 +0300',
        'cat_href': BASE + '/uslugi/sozdanie-sajtov/',
        'cat_text': 'Создание и продвижение сайтов',
        'body_file': 'body_prodvizhenie_sajta_v_top_yandeksa.html',
    },
    {
        'slug': 'nastrojka-celej-v-yandeks-metriki',
        'og_title': 'Настройка целей в Яндекс Метрике: пошаговый разбор',
        'meta_desc': ('Как настроить цели в Яндекс Метрике: типы целей, события на формы и кнопки, '
                      'воронка и отчёты. Что настроить в первую очередь и каких ошибок избегать.'),
        'og_desc': ('Цели в Яндекс Метрике: какие бывают, что настроить в первую очередь, как '
                    'связать с Директом и считать стоимость заявки.'),
        'img_alt': 'Настройка целей в Метрике: дашборд с графиком конверсии',
        'date_pub_iso': '2026-12-07T07:00:00+03:00',
        'date_mod_iso': '2026-12-07T01:00:00+00:00',
        'date_pub_rss': 'Mon, 07 Dec 2026 07:00:00 +0300',
        'date_mod_rss': 'Mon, 07 Dec 2026 13:00:00 +0300',
        'cat_href': BASE + '/uslugi/sozdanie-sajtov/',
        'cat_text': 'Создание и продвижение сайтов',
        'body_file': 'body_nastrojka_celej_v_yandeks_metriki.html',
    },
    {
        'slug': 'vygruzka-dannyh-iz-1c',
        'og_title': 'Выгрузка данных из 1С: как перестать собирать отчёты вручную',
        'meta_desc': ('Способы выгрузки данных из 1С: штатный экспорт, внешние обработки, отчёты по '
                      'расписанию и скрипт на Python. Когда автоматизация окупается и как начать.'),
        'og_desc': ('Способы выгрузить данные из 1С в Excel и когда имеет смысл автоматизация: '
                    'отчёты по расписанию, скрипты, интеграции.'),
        'img_alt': 'Выгрузка данных из 1С: таблица Excel и сервер баз данных',
        'date_pub_iso': '2026-12-07T10:00:00+03:00',
        'date_mod_iso': '2026-12-07T01:00:00+00:00',
        'date_pub_rss': 'Mon, 07 Dec 2026 10:00:00 +0300',
        'date_mod_rss': 'Mon, 07 Dec 2026 13:00:00 +0300',
        'cat_href': BASE + '/uslugi/1s-avtomatizaciya-ucheta/',
        'cat_text': '1С и автоматизация учёта',
        'body_file': 'body_vygruzka_dannyh_iz_1c.html',
    },
    {
        'slug': 'sajt-dlya-malogo-biznesa-skolko-stoit',
        'og_title': 'Сайт для малого бизнеса: сколько стоит и из чего складывается цена',
        'meta_desc': ('Сколько стоит сайт для малого бизнеса: из чего складывается цена, что '
                      'экономить нельзя, а где переплата не нужна. Три сценария по бюджету.'),
        'og_desc': ('Из чего складывается цена сайта для малого бизнеса: домен и хостинг, шаблон '
                    'или разработка, наполнение, аналитика. Что стоит экономии, а что нет.'),
        'img_alt': 'Сайт для малого бизнеса: макет страницы на ноутбуке',
        'date_pub_iso': '2026-12-07T13:00:00+03:00',
        'date_mod_iso': '2026-12-07T01:00:00+00:00',
        'date_pub_rss': 'Mon, 07 Dec 2026 13:00:00 +0300',
        'date_mod_rss': 'Mon, 07 Dec 2026 13:00:00 +0300',
        'cat_href': BASE + '/uslugi/sozdanie-sajtov/',
        'cat_text': 'Создание и продвижение сайтов',
        'body_file': 'body_sajt_dlya_malogo_biznesa_skolko_stoit.html',
    },
]
