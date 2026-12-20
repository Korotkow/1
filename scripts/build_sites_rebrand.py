# -*- coding: utf-8 -*-
"""
Сборка обновлённого scripts/fix_mirror_p2.py (репо Korotkow/1).

Что делает:
1) скачивает текущий main/scripts/fix_mirror_p2.py и живые gh-pages
   uslugi/sozdanie-sajtov/index.html, uslugi/index.html, index.html;
2) вырезает из живых страниц текущие ul-списки (якоря проверяются по счётчикам li);
3) собирает новый fix_mirror_p2.py: блок RENAME «Создание сайтов и WordPress» -> «Сайты»,
   публикация услуг sajt-na-bitriks и sajt-na-tilde по шаблону target-vk,
   11 точечных патчей (категория, каталог услуг, главная) и 2 резервные li-вставки;
4) проверяет синтаксис (ast.parse), контрольные якоря и печатает размер + sha256.

Результат: fix_mirror_p2.py рядом со скриптом. Затем файл заливается в main/scripts
репозитория Korotkow/1 и запускается workflow fix-mirror.yml.

Запуск:  python build_sites_rebrand.py
"""
import urllib.request
import ast
import hashlib
import json


def _head_sha(ref):
    try:
        req = urllib.request.Request(
            'https://api.github.com/repos/Korotkow/1/commits/%s?per_page=1' % ref,
            headers={'User-Agent': 'Mozilla/5.0'})
        return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())['sha']
    except Exception as e:
        print('WARN: не удалось получить SHA %s (%r), беру по имени ветки' % (ref, e))
        return ref


GP_SHA = _head_sha('gh-pages')
print('gh-pages HEAD:', GP_SHA)


def raw(path, ref='main'):
    req = urllib.request.Request(
        'https://raw.githubusercontent.com/Korotkow/1/%s/%s' % (ref, path),
        headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')


p2 = raw('scripts/fix_mirror_p2.py')
catp = raw('uslugi/sozdanie-sajtov/index.html', GP_SHA)
cati = raw('uslugi/index.html', GP_SHA)
home = raw('index.html', GP_SHA)


def cut_after(s, start_marker):
    a = s.find(start_marker)
    assert a != -1, 'start not found: ' + start_marker[:60]
    j = s.find('</ul>', a)
    return s[a:j + 5]


cat_ul1 = cut_after(catp, '<ul class="wp-block-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/')
assert cat_ul1.count('<li>') == 6, 'CAT UL1 anchor changed'
print('CAT UL1:', len(cat_ul1), 'li')
a1 = cati.find('<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/')
a2 = cati.find('<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/', a1 + 10)
top_ul = cati[a1:cati.find('</ul>', a1) + 5]
full_ul = cati[a2:cati.find('</ul>', a2) + 5]
assert top_ul.count('<li>') == 9 and full_ul.count('<li>') == 16, 'CATINDEX ul anchors changed'
print('CATINDEX TOP:', len(top_ul), 'li / FULL:', len(full_ul), 'li')


def li(slug, text, desc=''):
    d = (' — ' + desc) if desc else ''
    return '<li><a href="/uslugi/sozdanie-sajtov/%s/">%s</a>%s</li>' % (slug, text, d)


def ul(cls, items):
    return '<ul class="%s">%s</ul>' % (cls, ''.join(items))


CAT = '/uslugi/sozdanie-sajtov/'
new_cat_ul1 = ul('wp-block-list', [
    li('sozdanie-sajtov-pod-klyuch', 'Создание сайта или лендинга на WordPress', 'структура страниц, оформление и согласованные функции.'),
    li('zakazat-sozdanie-sajta', 'Заказать создание сайта', 'от структуры страниц до технической настройки и запуска.'),
    li('landing-na-zakaz', 'Лендинг на заказ', 'одностраничный сайт под задачу: оффер, заявки, мобильная версия и Метрика.'),
    li('internet-magazin-pod-klyuch', 'Интернет-магазин под ключ', 'каталог, карточки товаров, корзина и оформление заказов.'),
    li('sajt-na-bitriks', 'Сайт на 1С-Битрикс', 'каталог, интеграция с 1С и корпоративный сайт на полноценной CMS.'),
    li('sajt-na-tilde', 'Сайт на Тильде', 'быстрый запуск лендинга или визитки на конструкторе.'),
    li('nastrojka-wordpress-na-hostinge', 'Установка WordPress на хостинге', 'первичная настройка и проверка запуска.'),
    li('nastrojka-domena-dns-ssl', 'Настройка домена, DNS и HTTPS', 'подключение домена к хостингу и проверка сертификата.'),
])


def mli(slug, text):
    return '<li><a href="' + CAT + slug + '/">' + text + '</a></li>'


new_top_ul = ul('kc-svc-list', [
    mli('sozdanie-sajtov-pod-klyuch', 'Создание сайтов и лендингов на WordPress'),
    mli('zakazat-sozdanie-sajta', 'Заказать создание сайта'),
    mli('sajt-na-bitriks', 'Сайт на 1С-Битрикс'),
    mli('sajt-na-tilde', 'Сайт на Тильде'),
    mli('internet-magazin-pod-klyuch', 'Интернет-магазин под ключ'),
    mli('landing-na-zakaz', 'Лендинг на заказ'),
])
order_full = [
    ('sozdanie-sajtov-pod-klyuch', 'Создание сайтов и лендингов на WordPress'),
    ('zakazat-sozdanie-sajta', 'Заказать создание сайта'),
    ('sajt-na-bitriks', 'Сайт на 1С-Битрикс'),
    ('sajt-na-tilde', 'Сайт на Тильде'),
    ('internet-magazin-pod-klyuch', 'Интернет-магазин под ключ'),
    ('landing-na-zakaz', 'Лендинг на заказ'),
    ('nastrojka-wordpress-na-hostinge', 'Установка и настройка WordPress на хостинге'),
    ('nastrojka-domena-dns-ssl', 'Настройка домена, DNS и SSL-сертификата'),
    ('nastrojka-bazy-dannyh-wordpress', 'Настройка подключения WordPress к базе данных'),
    ('dorabotki-i-lechenie-wordpress', 'Доработка WordPress и исправление ошибок'),
    ('dorabotka-temy-wordpress-dizajn', 'Доработка темы WordPress под дизайн сайта'),
    ('adaptaciya-wordpress-dlya-mobilnyh', 'Адаптация сайта WordPress для мобильных устройств'),
    ('uskorenie-wordpress', 'Ускорение сайта WordPress и оптимизация загрузки'),
    ('tehnicheskaya-seo-nastrojka', 'Техническая SEO-настройка сайта'),
    ('nastrojka-yandex-metrika', 'Настройка Яндекс Метрики: цели и события'),
    ('nastrojka-yandex-direct', 'Настройка Яндекс Директа для малого бизнеса'),
    ('target-vk', 'Таргетированная реклама ВКонтакте'),
    ('seo-prodvizhenie-sajta', 'SEO-продвижение сайта'),
    ('seo-audit-sajta', 'SEO-аудит сайта'),
]
assert len(set(x[0] for x in order_full)) == 19
new_full_ul = ul('kc-svc-list', [mli(s, t) for s, t in order_full])

INTRO_OLD = ('В этом разделе собраны работы с сайтами на WordPress: создание и настройка, '
             'исправление конкретных ошибок, адаптация интерфейса и базовая техническая подготовка. '
             'Доступность каждой задачи определяется по текущей теме, плагинам, хостингу и исходным материалам.')
INTRO_NEW = ('В этом разделе собраны работы с сайтами: создание и настройка на WordPress, Bitrix и Tilda, '
             'исправление конкретных ошибок, адаптация интерфейса и базовая техническая подготовка. '
             'Доступность каждой задачи определяется по текущей платформе, хостингу и исходным материалам.')
TITLE_OLD = 'Создание сайтов и WordPress — услуги веб-разработки | Коротков'
TITLE_NEW = 'Создание сайтов: WordPress, Bitrix, Tilda — услуги | Коротков'
DESC_OLD = ('Создание сайтов и лендингов, настройка, доработка и исправление ошибок WordPress. '
            'Услуги веб-разработки с согласованием задач и результата.')
DESC_NEW = ('Создание сайтов и лендингов: WordPress, Bitrix и Tilda. Настройка, доработка, SEO и реклама. '
            'Согласуем задачу и цену до старта.')
CAT_DESC_OLD = ('Разработка сайтов и лендингов, установка и настройка WordPress, исправление ошибок, '
                'доработка темы, адаптация мобильной версии и базовая техническая подготовка.')
CAT_DESC_NEW = ('Разработка сайтов и лендингов на WordPress, Bitrix и Tilda, исправление ошибок, '
                'доработка темы, адаптация мобильной версии и базовая техническая подготовка.')
HOME_LEAD_OLD = 'Сайты на WordPress, Python-скрипты, сбор и обработка данных, VPS и серверы, 3D-моделирование деталей.'
HOME_LEAD_NEW = 'Сайты на WordPress, Bitrix и Tilda, Python-скрипты, сбор и обработка данных, VPS и серверы, 3D-моделирование деталей.'

BLOCK = f'''
# --- rebrand (20.12): раздел «Создание сайтов и WordPress» -> «Сайты» -------------------
# WordPress остаётся платформой и набором услуг, но уходит из названия раздела.
# Новые услуги: sajt-na-bitriks (1С-Битрикс) и sajt-na-tilde (Тильда) в этой же категории.
REN_OLD = 'Создание сайтов и WordPress'
REN_NEW = 'Создание сайтов'
_ren_files = _ren_n = 0
for f in html_files:
    if not os.path.isfile(f):
        continue
    with open(f, encoding='utf-8', errors='replace') as fh:
        _s = fh.read()
    _n = _s.count(REN_OLD)
    if not _n:
        continue
    _s = _s.replace(REN_OLD, REN_NEW)
    with open(f, 'w', encoding='utf-8') as fh:
        fh.write(_s)
    _ren_files += 1
    _ren_n += _n
print('SITES REBRAND: %d occurrence(s) in %d file(s)' % (_ren_n, _ren_files))


def _rep_file(path, old, new, n, label):
    """Идемпотентная точная замена: ошибка при несовпадении числа якорей."""
    if not os.path.isfile(path):
        print(label + ': FILE MISSING: ' + path)
        return
    with open(path, encoding='utf-8', errors='replace') as fh:
        _s = fh.read()
    if old not in _s and new in _s:
        print(label + ': already applied')
        return
    _c = _s.count(old)
    if _c != n:
        raise RuntimeError(label + ': anchor count ' + str(_c) + ' != ' + str(n))
    _s = _s.replace(old, new)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(_s)
    print(label + ': ' + str(n) + ' replacement(s)')


NL = chr(10)
TA = chr(9)
CATPAGE = 'uslugi/sozdanie-sajtov/index.html'
CATINDEX = 'uslugi/index.html'
HOMEPAGE = 'index.html'



def _publish_service(slug, title, desc, h1, new_date, og_image, body_module, label, cat_label=None):
    """Публикация услуги по шаблону target-vk (идемпотентно)."""
    _tpl = 'uslugi/sozdanie-sajtov/target-vk/index.html'
    _page = os.path.join('uslugi', 'sozdanie-sajtov', slug, 'index.html')
    _url = 'https://ipkorotkov.online/uslugi/sozdanie-sajtov/' + slug + '/'
    _body_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), body_module)
    _g = {{}}
    exec(compile(open(_body_src, encoding='utf-8').read(), _body_src, 'exec'), _g)
    _body = _g['BODY']
    if os.path.isfile(_page) and slug in open(_page, encoding='utf-8', errors='replace').read():
        print(label + ': page already present, skip')
    else:
        _s = open(_tpl, encoding='utf-8').read()
        for _old, _new, _cnt in [
            ('target-vk', slug, 7),
            (TV_TITLE, title, 3),
            (TV_DESC, desc, 3),
            (TV_H1, h1, 2),
            (NEW_DATE_TV, new_date, 3),
            ('covers/cover-analytics.webp', og_image, 1),
        ]:
            _c = _s.count(_old)
            if _c != _cnt:
                raise RuntimeError(label + ': template anchor count mismatch for ' + _old[:40])
            _s = _s.replace(_old, _new)
        _start = ('<div class="entry-content alignfull wp-block-post-content has-global-padding '
                  'is-layout-constrained wp-block-post-content-is-layout-constrained">' + NL)
        _end = (NL + '</div>' + NL + TA + '</div>' + NL + TA + NL + '</main>')
        _i = _s.index(_start) + len(_start)
        _j = _s.index(_end, _i)
        _s = _s[:_i] + _body + _s[_j:]
        os.makedirs(os.path.dirname(_page), exist_ok=True)
        with open(_page, 'w', encoding='utf-8') as _fh:
            _fh.write(_s)
        print(label + ': page built (' + str(len(_s)) + ' bytes)')
    _smf = 'post-sitemap.xml'
    _sm = open(_smf, encoding='utf-8').read()
    if _url in _sm:
        print(label + ': post-sitemap already has URL')
    else:
        _blk = (NL + TA + '<url>' + NL + TA * 2 + '<loc>' + _url + '</loc>'
                + NL + TA * 2 + '<lastmod>' + new_date + '</lastmod>' + NL + TA + '</url>' + NL)
        _idx = _sm.find('</urlset>')
        _sm = _sm[:_idx] + _blk + _sm[_idx:]
        with open(_smf, 'w', encoding='utf-8') as _fh:
            _fh.write(_sm)
        print(label + ': post-sitemap URL added')
    _li = '<li><a href="/uslugi/sozdanie-sajtov/' + slug + '/">' + (cat_label or h1.split(':')[0]) + '</a></li>'
    _ci = open(CATINDEX, encoding='utf-8', errors='replace').read()
    if _li in _ci:
        print(label + ': catalog li already present')
    else:
        print(label + ': WARN catalog li missing (expected from FULL-UL patch)')


NEW_DATE_SITES = '2026-12-20T10:30:00+00:00'
_publish_service(
    'sajt-na-bitriks',
    'Сайт на 1С-Битрикс под ключ — разработка и настройка | Коротков',
    'Разработка сайта на 1С-Битрикс под ключ: структура, каталог, интеграция с 1С, интернет-магазин. Оценка и цена до старта, удалённо.',
    'Сайт на 1С-Битрикс под ключ',
    NEW_DATE_SITES,
    'covers/cover-bitrix.webp',
    'publish_bitrix_body.py',
    'BITRIX',
    'Сайт на 1С-Битрикс',
)
_publish_service(
    'sajt-na-tilde',
    'Сайт на Тильде (Tilda) — создание и настройка | Коротков',
    'Создание сайта на Тильде: структура, дизайн блоков, домен и SSL, Яндекс Метрика, заявки в Telegram. Базовая SEO-подготовка.',
    'Сайт на Тильде: создание и настройка',
    NEW_DATE_SITES,
    'covers/cover-tilda.webp',
    'publish_tilda_body.py',
    'TILDA',
    'Сайт на Тильде',
)


# --- точечные правки: категорийная страница, каталог услуг, главная ---------------------
# Каждый патч — отдельно: падение одного не блокирует остальные.
_SITES_PATCHES = [
    (CATPAGE, 'Создание сайтов и WordPress — услуги веб-разработки | Коротков', 'Создание сайтов: WordPress, Bitrix, Tilda — услуги | Коротков', 3, 'CAT TITLE'),
    (CATPAGE, 'Создание сайтов и лендингов, настройка, доработка и исправление ошибок WordPress. Услуги веб-разработки с согласованием задач и результата.', 'Создание сайтов и лендингов: WordPress, Bitrix и Tilda. Настройка, доработка, SEO и реклама. Согласуем задачу и цену до старта.', 3, 'CAT DESC'),
    (CATPAGE, 'В этом разделе собраны работы с сайтами на WordPress: создание и настройка, исправление конкретных ошибок, адаптация интерфейса и базовая техническая подготовка. Доступность каждой задачи определяется по текущей теме, плагинам, хостингу и исходным материалам.', 'В этом разделе собраны работы с сайтами: создание и настройка на WordPress, Bitrix и Tilda, исправление конкретных ошибок, адаптация интерфейса и базовая техническая подготовка. Доступность каждой задачи определяется по текущей платформе, хостингу и исходным материалам.', 1, 'CAT INTRO'),
    (CATPAGE, 'Доработка и качество работы сайта', 'WordPress и доработка сайта', 1, 'CAT H3-2'),
    (CATPAGE, "@@OLD_CAT_UL1@@", "@@NEW_CAT_UL1@@", 1, 'CAT UL1'),
    (CATINDEX, '01 · САЙТЫ И WORDPRESS', '01 · САЙТЫ', 1, 'CATIDX KICKER'),
    (CATINDEX, 'Разработка сайтов и лендингов, установка и настройка WordPress, исправление ошибок, доработка темы, адаптация мобильной версии и базовая техническая подготовка.', 'Разработка сайтов и лендингов на WordPress, Bitrix и Tilda, исправление ошибок, доработка темы, адаптация мобильной версии и базовая техническая подготовка.', 1, 'CATIDX DESC'),
    (CATINDEX, "@@OLD_TOP@@", "@@NEW_TOP@@", 1, 'CATIDX TOP-UL'),
    (CATINDEX, "@@OLD_FULL@@", "@@NEW_FULL@@", 1, 'CATIDX FULL-UL'),
    (HOMEPAGE, '<h3>Сайты и WordPress</h3>', '<h3>Сайты</h3>', 1, 'HOME H3'),
    (HOMEPAGE, 'Сайты на WordPress, Python-скрипты, сбор и обработка данных, VPS и серверы, 3D-моделирование деталей.', 'Сайты на WordPress, Bitrix и Tilda, Python-скрипты, сбор и обработка данных, VPS и серверы, 3D-моделирование деталей.', 1, 'HOME LEAD'),
]
for _path, _old, _new, _n, _label in _SITES_PATCHES:
    try:
        _rep_file(_path, _old, _new, _n, _label)
    except Exception as _e:
        print(_label + ' FAIL: ' + repr(_e))


def _li_insert(path, after_anchor, new_li, label):
    """Идемпотентная вставка li после якоря (однократно)."""
    if not os.path.isfile(path):
        print(label + ': FILE MISSING: ' + path)
        return
    _s = open(path, encoding='utf-8', errors='replace').read()
    if new_li in _s:
        print(label + ': li already present')
        return
    _c = _s.count(after_anchor)
    if _c != 1:
        print(label + ': WARN anchor count ' + str(_c) + ' != 1, skipped')
        return
    _s = _s.replace(after_anchor, after_anchor + new_li, 1)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(_s)
    print(label + ': li inserted')


_LI_BITRIX = '<li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a></li>'
_LI_TILDA = '<li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a></li>'
_li_insert(CATINDEX, '<li><a href="/uslugi/sozdanie-sajtov/nastrojka-yandex-direct/">Настройка Яндекс Директа для малого бизнеса</a></li>', _LI_BITRIX + _LI_TILDA, 'CATIDX NEW-LI')
_LI_CAT_BITRIX = '<li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a> — каталог, интеграция с 1С и корпоративный сайт на полноценной CMS.</li>'
_LI_CAT_TILDA = '<li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a> — быстрый запуск лендинга или визитки на конструкторе.</li>'
_li_insert(CATPAGE, '<li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка WordPress на хостинге</a>', _LI_CAT_BITRIX + _LI_CAT_TILDA, 'CATPAGE NEW-LI')

'''

for k, v in [('OLD_CAT_UL1', cat_ul1), ('NEW_CAT_UL1', new_cat_ul1),
             ('OLD_TOP', top_ul), ('NEW_TOP', new_top_ul),
             ('OLD_FULL', full_ul), ('NEW_FULL', new_full_ul)]:
    BLOCK = BLOCK.replace('"@@%s@@"' % k, repr(v))
    assert '@@' + k + '@@' not in BLOCK, k

anchor = '# --- bump dark-neon.css version after stylesheet update -------------------'
i = p2.find(anchor)
assert i != -1, 'p2 anchor not found'
new_p2 = p2[:i] + BLOCK + p2[i:]
open('fix_mirror_p2.py', 'w', encoding='utf-8').write(new_p2)
ast.parse(new_p2)
for mark in ['NL = chr(10)', 'cat_label=None', '_LI_CAT_BITRIX', 'NEW_DATE_SITES',
             'covers/cover-bitrix.webp', 'covers/cover-tilda.webp',
             'CAT TITLE', 'CATIDX FULL-UL', 'already applied']:
    assert mark in new_p2, mark
assert new_p2.count("_end = (NL + '</div>' + NL + TA + '</div>' + NL + TA + NL + '</main>')") == 1
print('BUILT size:', len(new_p2))
print('sha256:', hashlib.sha256(open('fix_mirror_p2.py', 'rb').read()).hexdigest())
print('OK: fix_mirror_p2.py готов, залей его в main/scripts репозитория Korotkow/1')
