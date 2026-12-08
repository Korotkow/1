# -*- coding: utf-8 -*-
"""Manifest of blog articles to build (tools/blog-posts/build_blog.py).

Each entry: slug, og_title, meta_desc, og_desc, img_alt, publication
dates (ISO for the page/sitemap/card, RFC for RSS), category link for
the author block, and the body file name (body_<slug>.html in this
dir). Already-built articles stay in the list for idempotent reruns;
new articles are appended.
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
        'date_pub_ru': '7 декабря, 2026',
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
        'date_pub_ru': '7 декабря, 2026',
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
        'date_pub_ru': '7 декабря, 2026',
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
        'date_pub_ru': '7 декабря, 2026',
        'cat_href': BASE + '/uslugi/sozdanie-sajtov/',
        'cat_text': 'Создание и продвижение сайтов',
        'body_file': 'body_sajt_dlya_malogo_biznesa_skolko_stoit.html',
    },
    {
        'slug': 'avtomatizaciya-malogo-biznesa-2026',
        'og_title': 'Автоматизация малого бизнеса в 2026: пять задач, которые стоит отдать скриптам',
        'meta_desc': ('Что реально автоматизировать малому бизнесу в 2026: выгрузка из 1С в Excel, '
                      'документы с нейросетями, цели в Яндекс Метрике, настройка Директа, карточки '
                      'маркетплейсов. Без накруток и обещаний топов.'),
        'og_desc': ('Выгрузка из 1С в Excel, документы с нейросетями, цели в Метрике, Директ и '
                    'карточки маркетплейсов: что стоит автоматизировать и как это работает на '
                    'практике.'),
        'img_alt': 'Автоматизация малого бизнеса: таблица, граф нейросети и шестерёнки',
        'date_pub_iso': '2026-12-06T04:00:00+03:00',
        'date_mod_iso': '2026-12-06T01:00:00+00:00',
        'date_pub_rss': 'Sun, 06 Dec 2026 04:00:00 +0300',
        'date_mod_rss': 'Sun, 06 Dec 2026 07:00:00 +0300',
        'date_pub_ru': '6 декабря, 2026',
        'cat_href': BASE + '/uslugi/programmirovaniye-avtomatizaciya/',
        'cat_text': 'Программирование и автоматизация',
        'body_file': 'body_avtomatizaciya_malogo_biznesa_2026.html',
    },
    {
        'slug': 'avtomatizaciya-otchetov-excel-python',
        'og_title': 'Автоматизация отчётов и Excel на Python: как перестать считать руками',
        'meta_desc': ('Ручные
                      ' отчёты в Excel съедают часы каждую неделю. Рассказываю, какие задачи '
                      'берёт на себя скрипт на Python, как он работает и что нужно, чтобы запустить '
                      'автоматизацию.'),
        'og_desc': ('Ручные отчёты в Excel съедают часы каждую неделю. Какие задачи берёт на себя '
                    'скрипт на Python и что нужно, чтобы запустить автоматизацию.'),
        'img_alt': 'Автоматизация отчётов: таблица, шестерёнка автоматизации и график',
        'date_pub_iso': '2026-12-05T03:00:00+03:00',
        'date_mod_iso': '2026-12-05T00:00:00+00:00',
        'date_pub_rss': 'Sat, 05 Dec 2026 03:00:00 +0300',
        'date_mod_rss': 'Sat, 05 Dec 2026 06:00:00 +0300',
        'date_pub_ru': '5 декабря, 2026',
        'cat_href': BASE + '/uslugi/programmirovaniye-avtomatizaciya/',
        'cat_text': 'Программирование и автоматизация',
        'body_file': 'body_avtomatizaciya_otchetov_excel_python.html',
    },
    {
        'slug': 'vps-dlya-biznesa-kak-vybrat',
        'og_title': 'VPS для бизнеса: как выбрать сервер и не переплатить',
        'meta_desc': ('Как выбрать VPS для бизнеса: когда обычного хостинга мало, какие характеристики '
                      'важны (CPU, RAM, SSD, локация), сколько стоит и что настроить сразу после покупки.'),
        'og_desc': ('Когда сайту и сервисам нужен VPS: ресурсы, локация, цена, безопасность. '
                    'Практичный разбор выбора без переплаты.'),
        'img_alt': 'VPS для бизнеса: серверные стойки и выбор конфигурации',
        'date_pub_iso': '2026-12-07T19:00:00+03:00',
        'date_mod_iso': '2026-12-07T16:00:00+00:00',
        'date_pub_rss': 'Sun, 07 Dec 2026 19:00:00 +0300',
        'date_mod_rss': 'Sun, 07 Dec 2026 19:00:00 +0300',
        'date_pub_ru': '7 декабря, 2026',
        'cat_href': BASE + '/uslugi/servery-vps-vpn/',
        'cat_text': 'Серверы, VPS и VPN',
        'body_file': 'body_vps_dlya_biznesa_kak_vybrat.html',
    },
    {
        'slug': 'chatboty-dlya-biznesa',
        'og_title': 'Чат-боты для бизнеса: что они делают, сколько стоят и как внедрить',
        'meta_desc': ('Какие бывают чат-боты для бизнеса, какие задачи они закрывают, сколько стоит '
                      'создание на конструкторе и под заказ, как внедрить бот и не разочароваться.'),
        'og_desc': ('Чат-боты для бизнеса: задачи, виды, рыночные цены, этапы внедрения и частые '
                    'ошибки. Что бот закрывает с первого дня, а что остаётся за людьми.'),
        'img_alt': 'Чат-боты для бизнеса: переписка с клиентом в мессенджере',
        'date_pub_iso': '2026-12-08T09:30:00+03:00',
        'date_mod_iso': '2026-12-08T06:30:00+00:00',
        'date_pub_rss': 'Tue, 08 Dec 2026 09:30:00 +0300',
        'date_mod_rss': 'Tue, 08 Dec 2026 09:30:00 +0300',
        'date_pub_ru': '8 декабря, 2026',
        'cat_href': BASE + '/uslugi/programmirovanie-avtomatizaciya/',
        'cat_text': 'Программирование и автоматизация',
        'body_file': 'body_chatboty_dlya_biznesa.html',
    }]
