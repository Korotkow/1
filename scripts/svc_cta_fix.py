"""Service pages (/uslugi/...): early + mid CTA and article-CTA cleanup.

Runs at the end of fix_mirror.py (triggered from the subprocess shim when
the final `git rm -r --cached main-repo` call happens). Uses the globals
of fix_mirror.py (html_files, RE_MAIN_BLOCK, BASE, urllib, re, os).

1. Pages under /uslugi/ (from post-sitemap.xml AND page-sitemap.xml,
   deduplicated) get:
   - an early CTA right after the intro paragraph (visible without scroll);
   - a mid-page CTA before the h2 closest to the middle of the content; on
     pages without any h2 the mid CTA is placed before the last </p> in
     <main> instead.
   Idempotent: markers class="ipk-cta-early" / class="ipk-cta-mid"; an
   existing early section whose text differs from the current one is
   replaced in place (keeps older deployments in sync).
2. The "Нужна помощь по теме статьи?" sections appended by the post-CTA
   block of fix_mirror.py on every run are removed from service pages
   entirely (they are article-only) and de-duplicated elsewhere (only the
   first one is kept). This stops the duplication that accumulated for
   weeks of mirror runs.
"""
import os
import re
import urllib.parse

_m = __import__("__main__")
BASE = _m.BASE
RE_MAIN_BLOCK = _m.RE_MAIN_BLOCK
html_files = _m.html_files

NL = chr(10)
BS = chr(92)

RE_ART_CTA = re.compile(
    '<section style="margin-top:2rem;padding:1rem 1' + BS + '.25rem;'
    'border:1px solid #cfd8dc;border-radius:12px;">'
    '<p style="margin:0;"><strong>Нужна помощь по теме статьи' + BS + '?</strong>.*?</section>' + NL + '?',
    re.S,
)
RE_EARLY_SEC = re.compile('<section class="ipk-cta-early"[^>]*>.*?</section>' + NL + '?', re.S)
RE_FIRST_P = re.compile('<p class="wp-block-paragraph"' + BS + 's?[^>]*>.*?</p>', re.S)
RE_H2 = re.compile('<h2 class="wp-block-heading"')


def _svc_cta(kind, text):
    return (
        '<section class="ipk-cta-%s" style="margin-top:2rem;padding:1rem 1.25rem;'
        'border:1px solid #cfd8dc;border-radius:12px;">'
        '<p style="margin:0;">%s</p></section>' + NL
    ) % (kind, text)


SVC_CTA_EARLY = (
    '<strong>Нужна помощь с этой задачей?</strong> Опишите её через '
    '<a href="/contacts/#order-form">форму заявки</a>, в разделе '
    '<a href="/uslugi/">услуг</a> или '
    '<a href="https://t.me/+79641519362">напишите в Telegram</a> — '
    'отвечу с объёмом работ, сроками и стоимостью до старта.'
)
SVC_CTA_MID = (
    '<strong>Задача похожа на вашу?</strong> Напишите через '
    '<a href="/contacts/#order-form">форму заявки</a> или в '
    '<a href="https://t.me/+79641519362">Telegram</a> — разберём ситуацию и '
    'согласуем объём работ до старта.'
)


def patch_service_page(s):
    notes = []
    orig = s
    n = len(RE_ART_CTA.findall(s))
    if n:
        s = RE_ART_CTA.sub('', s)
        notes.append('rm_cta=%d' % n)
    m_main = RE_MAIN_BLOCK.search(s)
    if not m_main:
        return orig, notes + ['NO_MAIN']
    m_start, m_end = m_main.start(), m_main.end()
    ec = s.find('<div class="entry-content', m_start)
    if ec == -1 or ec > m_end:
        return orig, notes + ['NO_ENTRY_CONTENT']
    if 'ipk-cta-early' in s:
        fresh = _svc_cta('early', SVC_CTA_EARLY)
        if RE_EARLY_SEC.search(s) and RE_EARLY_SEC.search(s).group(0) != fresh:
            s = RE_EARLY_SEC.sub(lambda m: fresh, s, count=1)
            notes.append('early=updated')
    else:
        p = RE_FIRST_P.search(s, ec)
        if not p:
            return orig, notes + ['NO_FIRST_P']
        ins = _svc_cta('early', SVC_CTA_EARLY)
        s = s[:p.end()] + NL + ins + s[p.end():]
        notes.append('early=1')
    if 'ipk-cta-mid' not in s:
        h1p = s.find('<h1 class="wp-block-post-title"', m_start)
        mid_point = (h1p + m_end) // 2
        h2s = [mm.start() for mm in RE_H2.finditer(s) if mm.start() < m_end]
        if h2s:
            target = min(h2s, key=lambda x: abs(x - mid_point))
            s = s[:target] + NL + _svc_cta('mid', SVC_CTA_MID) + s[target:]
            notes.append('mid=1')
        else:
            lp = s.rfind('</p>', m_start, m_end)
            if lp == -1 or lp < m_start:
                notes.append('mid=NO_H2')
            else:
                s = s[:lp] + NL + _svc_cta('mid', SVC_CTA_MID) + s[lp:]
                notes.append('mid=fallback')
    return s, notes


def dedup_article_cta(s):
    hits = list(RE_ART_CTA.finditer(s))
    if len(hits) > 1:
        out = [s[:hits[0].start()], hits[0].group(0)]
        last = hits[0].end()
        for mm in hits[1:]:
            out.append(s[last:mm.start()])
            last = mm.end()
        out.append(s[last:])
        return ''.join(out), len(hits) - 1
    return s, 0


svc_added = svc_skipped = svc_rm_cta = dedup_pages = dedup_removed = 0
svc_notes = {}
locs = []
for sm_name in ("post-sitemap.xml", "page-sitemap.xml"):
    if os.path.exists(sm_name):
        with open(sm_name, encoding="utf-8") as fh:
            locs += re.findall(r"<loc>([^<]+)</loc>", fh.read())
svc_urls = sorted({u.strip() for u in locs if "/uslugi/" in u})
print("SVC CTA: service urls in sitemaps: %d" % len(svc_urls))
for u in svc_urls:
    path = urllib.parse.unquote(u[len(BASE):].lstrip("/"))
    if not os.path.isfile(path):
        path = path.rstrip("/") + "/index.html"
        if not os.path.isfile(path):
            print("SVC CTA: file not found for %s" % u)
            svc_skipped += 1
            continue
    with open(path, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    new, notes = patch_service_page(s)
    if new != s:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
        svc_added += 1
    else:
        svc_skipped += 1
    svc_notes[path] = notes
    for n in notes:
        if n.startswith('rm_cta='):
            svc_rm_cta += int(n.split('=')[1])

for f in html_files:
    if not os.path.isfile(f):
        continue
    if "/uslugi/" in f:
        continue
    with open(f, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    new, removed = dedup_article_cta(s)
    if removed:
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(new)
        dedup_pages += 1
        dedup_removed += removed
print("Service pages CTA patched: %d (skipped: %d, article-CTA sections removed: %d)"
      % (svc_added, svc_skipped, svc_rm_cta))
print("Article-CTA dedup on other pages: %d files cleaned, %d duplicates removed"
      % (dedup_pages, dedup_removed))
bad = [p for p, ns2 in svc_notes.items() if any(n.startswith(('NO_', 'mid=NO')) for n in ns2)]
if bad:
    print("SVC CTA NOTES (problems):")
    for p in bad:
        print("   ", p, svc_notes[p])

# --- UE (Unreal Engine) paragraph on the "Программа на заказ" page (idempotent) ---
UE_PAGE = os.path.join("uslugi", "programmirovanie-avtomatizaciya", "programma-na-zakaz", "index.html")
UE_OLD = ('делаются программно.</p>' + NL +
          '<p class="wp-block-paragraph"><strong>Чтобы заказать программу</strong>')
UE_INSERT = ('<p class="wp-block-paragraph">Игровые движки — тоже из этой серии: на заказ — настройка Unreal Engine (разбор и настройка проекта, рендер, упаковка сборки) и простые скрипты под игровую логику. Пример своей работы — <a href="/portfolio/">в портфолио</a>; задачу описывайте как обычно: что нужно настроить и в каком состоянии проект.</p>')
UE_NEW = ('делаются программно.</p>' + NL + UE_INSERT + NL +
          '<p class="wp-block-paragraph"><strong>Чтобы заказать программу</strong>')
if not os.path.isfile(UE_PAGE):
    print("UE PATCH: page missing:", UE_PAGE)
else:
    _ue_s = open(UE_PAGE, encoding="utf-8").read()
    if UE_INSERT in _ue_s:
        print("UE PATCH: already present, skip")
    else:
        _ue_n = _ue_s.count(UE_OLD)
        if _ue_n != 1:
            print("UE PATCH: anchor count %d != 1 - SKIP (layout changed?)" % _ue_n)
        else:
            open(UE_PAGE, "w", encoding="utf-8").write(_ue_s.replace(UE_OLD, UE_NEW))
            print("UE PATCH: paragraph inserted into programma-na-zakaz")

# --- Content patches for live service pages (idempotent, data-driven) ---
# Each patch: (tag, page, old, new, idem_fragment). Applied if idem_fragment
# is absent and `old` occurs exactly once. 19.12.2026 — UE/PHP/AI wording.
CONTENT_PATCHES = [
    ("PROG-UE",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "programma-na-zakaz", "index.html"),
     'и простые скрипты под игровую логику. Пример своей работы — <a href="/portfolio/">в портфолио</a>',
     'и простые скрипты под игровую логику — в том числе настройку через Python-плагины: вместо ручного перебора настроек в интерфейсе работает скрипт, который воспроизводит нужные действия, а разбор проектов и отладку ускоряю с помощью ИИ. Пример своей работы — <a href="/portfolio/">в портфолио</a>',
     'настройку через Python-плагины'),
    ("PROG-AI",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "programma-na-zakaz", "index.html"),
     '<p class="wp-block-paragraph"><strong>Чтобы заказать программу</strong>',
     '<h3 class="wp-block-heading">Настройка ИИ: ассистенты и агенты для бизнеса</h3>' + NL +
     '<p class="wp-block-paragraph">Ещё одно направление — настройка ИИ под конкретные задачи: ИИ-ассистенты и боты, которые отвечают клиентам, разбирают заявки и документы, готовят черновики ответов. Подключаю таких помощников к сайту, Telegram и рабочим таблицам; для точности задаю правила и примеры, а не обучаю модель с нуля. Пример из практики — <a href="/portfolio/">мессенджер «Контур» с ИИ-ассистентом</a>: обычная программа, у которой есть ИИ-помощник для рабочей переписки. Скрипты и программы с ИИ-функциями автоматизируют то, что раньше делалось вручную: классификация заявок, извлечение данных из текстов, первичная сортировка писем.</p>' + NL +
     '<p class="wp-block-paragraph"><strong>Чтобы заказать программу</strong>',
     'Настройка ИИ: ассистенты и агенты'),
    ("SKR-LI",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "skripty-na-zakaz", "index.html"),
     '<li>правка готовых скриптов: починка чужого кода, который перестал работать или падает с ошибкой.</li>',
     '<li>правка готовых скриптов: починка чужого кода, который перестал работать или падает с ошибкой;</li>' + NL +
     '<li>скрипты на PHP для сайтов: формы и обработчики заявок, интеграции с API, точечные правки тем и плагинов WordPress;</li>' + NL +
     '<li>скрипты с ИИ-функциями: классификация и разбор заявок, извлечение данных из текстов, автоответы через API нейросетей.</li>',
     'скрипты на PHP для сайтов'),
    ("SKR-PHP",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "skripty-na-zakaz", "index.html"),
     'сервер, браузер, Excel или рабочий компьютер без установленного Python.</p>',
     'сервер, браузер, Excel или рабочий компьютер без установленного Python.</p>' + NL +
     '<p class="wp-block-paragraph">PHP-скрипты чаще всего нужны для сайтов: обработка форм и заявок, работа с базой данных и API, точечные правки тем и плагинов WordPress. Из этой серии в <a href="/portfolio/">портфолио</a> — плеер с плейлистами: каталог треков, воспроизведение и экспорт списка; такую связку можно собрать и для сайта музыканта или группы — с библиотекой треков и удобной навигацией.</p>',
     'PHP-скрипты чаще всего нужны'),
    ("M3D-CODE",
     os.path.join("uslugi", "3d-modelirovanie", "index.html"),
     '<h2 class="wp-block-heading">От чего зависит объём работ</h2>',
     '<h2 class="wp-block-heading">Скриптовое моделирование: Blender и SolidWorks с помощью ИИ</h2>' + NL + NL + NL + '<p class="wp-block-paragraph">Есть и второй путь: объекты строятся не вручную, а кодом. В Blender это Python-скрипты: один и тот же скрипт строит серию однотипных объектов с разными размерами из таблицы — втулки, пластины, корпуса, крепёж; геометрия воспроизводится точно, а при изменении параметров модель пересобирается заново. Для 3D-печати скрипт сразу отдаёт нужный формат файла. В SolidWorks аналогичную работу делают макросы: построение детали и экспорт по заданным параметрам, например выгрузка DXF под лазерную резку. Скрипты и макросы готовлю с помощью ИИ: генерирую заготовку, проверяю на ваших данных и довожу до результата.</p>' + NL + NL + NL + '<p class="wp-block-paragraph">Такой способ подходит, когда нужна не одна уникальная деталь, а серия или параметрическая модель: одинаковые детали разных размеров, повторяемая геометрия для сборки, наборы под 3D-печать. Если задача — единичная деталь по чертежу, быстрее смоделировать её вручную. Что выбрать — обсуждаем до старта: опишите задачу и приложите пример данных.</p>' + NL + NL + NL + '<h2 class="wp-block-heading">От чего зависит объём работ</h2>',
     'Скриптовое моделирование: Blender и SolidWorks'),
    ("VNB-TITLE",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "vnedrenie-ii-v-biznes", "index.html"),
     '<title>ИИ-ассистент для компании: внедрение и автоматизация процессов | Коротков</title>',
     '<title>Внедрение ИИ в бизнес: ИИ-агенты и ассистенты на заказ | Коротков</title>',
     'Внедрение ИИ в бизнес: ИИ-агенты и ассистенты на заказ'),
    ("VNB-DESC",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "vnedrenie-ii-v-biznes", "index.html"),
     '<meta name="description" content="ИИ-ассистент для компании и автоматизация с помощью нейросети: сценарии для сотрудников и клиентов, интеграции, пилот и контроль качества." />',
     '<meta name="description" content="Внедрение ИИ в бизнес: настройка ИИ-агентов и ассистентов для малого бизнеса. Telegram, сайт, таблицы и документы. Пилот и смета до старта." />',
     'настройка ИИ-агентов и ассистентов для малого бизнеса'),
    ("VNB-PARA",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "vnedrenie-ii-v-biznes", "index.html"),
     '<h2 class="wp-block-heading">Какие задачи автоматизировать первыми</h2>',
     '<p class="wp-block-paragraph">Заявки на внедрение ИИ приходят в двух форматах: нужна настройка ИИ-агента (AI-агента) под один процесс — разбор заявок, писем или документов — либо ИИ-ассистент для команды, который помогает с документами, отчётами и повторяющейся рутиной. Первый сценарий чаще про клиента и продажи, второй — про сотрудников. Ниже — с каких задач обычно начинают и как проходит внедрение.</p>' + NL + '<h2 class="wp-block-heading">Какие задачи автоматизировать первыми</h2>',
     'настройка ИИ-агента (AI-агента)'),
    ("VNB-FAQ",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "vnedrenie-ii-v-biznes", "index.html"),
     '<h3 class="wp-block-heading">Нейросети заменят сотрудников?</h3>' + NL + '<p class="wp-block-paragraph">На практике внедрение ИИ смещает рутину, а не людей: черновики и разбор типовых случаев делаются быстрее, решения в сложных ситуациях всё равно принимает человек. Сценарии проектируются так, чтобы ошибки моделей находились на проверке, а не доезжали до клиентов.</p>',
     '<h3 class="wp-block-heading">Нейросети заменят сотрудников?</h3>' + NL + '<p class="wp-block-paragraph">На практике внедрение ИИ смещает рутину, а не людей: черновики и разбор типовых случаев делаются быстрее, решения в сложных ситуациях всё равно принимает человек. Сценарии проектируются так, чтобы ошибки моделей находились на проверке, а не доезжали до клиентов.</p>' + NL + '<h3 class="wp-block-heading">Можно ли заказать ИИ-агента под один процесс?</h3>' + NL + '<p class="wp-block-paragraph">Да, это самый частый формат для малого бизнеса: разработка ИИ-агента на заказ начинается не с «обучения модели», а с описания процесса — что агент читает (заявки, письма, таблицы, документы), какие действия выполняет (отвечает, классифицирует, вносит данные в CRM, собирает отчёт) и когда передаёт управление человеку. Затем задаются правила и примеры: я готовлю ИИ-агентов с помощью нейросетей, задавая сценарии и примеры, а не обучаю модель с нуля. Подключение — к Telegram, сайту, CRM или таблицам; пилот обычно закрывается на одном-двух процессах.</p>',
     'Можно ли заказать ИИ-агента под один процесс?'),
    ("CB-TITLE",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "chat-bot-dlya-biznesa", "index.html"),
     '<title>Чат-бот для бизнеса: заявки, рассылки и поддержка | Коротков</title>',
     '<title>ИИ-бот и чат-бот для бизнеса: разработка на заказ | Коротков</title>',
     'ИИ-бот и чат-бот для бизнеса: разработка на заказ'),
    ("CB-DESC",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "chat-bot-dlya-biznesa", "index.html"),
     '<meta name="description" content="Чат-бот для бизнеса: приём заявок 24/7, ответы на типовые вопросы, рассылки и интеграции с CRM и 1С. Telegram, MAX или сайт. Смета — до старта." />',
     '<meta name="description" content="Разработка ИИ-бота для бизнеса на заказ: Telegram, MAX, сайт. Заявки 24/7, ответы по базе знаний, интеграции с CRM и 1С. Смета до старта." />',
     'Разработка ИИ-бота для бизнеса на заказ: Telegram, MAX, сайт'),
    ("CB-PARA",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "chat-bot-dlya-biznesa", "index.html"),
     '<h2 class="wp-block-heading">Что умеет бот</h2>',
     '<p class="wp-block-paragraph">Разработка ИИ-ботов для бизнеса сегодня чаще всего означает подключение языковой модели к телеграм-боту или чату на сайте: бот понимает вопросы клиентов своими словами, отвечает по подготовленной базе знаний и передаёт сложные обращения менеджеру. Такой ИИ-бот дороже сценарного, но для поддержки и консультаций работает там, где кнопок недостаточно.</p>' + NL + '<h2 class="wp-block-heading">Что умеет бот</h2>',
     'подключение языковой модели к телеграм-боту'),
    ("CB-FAQ",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "chat-bot-dlya-biznesa", "index.html"),
     '<h3 class="wp-block-heading">Чем бот отличается от нейро-ассистента?</h3>' + NL + '<p class="wp-block-paragraph">Сценарный бот работает по описанной логике: предсказуемо, быстро и без генерации «от себя». Нейро-ассистент использует языковую модель для свободного диалога и разбора документов — он сложнее и дороже. Для типовых заявок и опросов чаще всего достаточно сценарного бота.</p>',
     '<h3 class="wp-block-heading">Чем ИИ-бот отличается от сценарного?</h3>' + NL + '<p class="wp-block-paragraph">Сценарный бот работает по описанной логике: предсказуемо, быстро и без генерации «от себя». ИИ-бот использует языковую модель: разбирает свободные вопросы клиентов, отвечает по базе знаний и документам, передаёт сложное сотруднику. Разработка ИИ-бота на заказ требует настройки правил и проверки ответов на реальных обращениях, поэтому стоит дороже. Для типовых заявок и опросов чаще всего достаточно сценарного бота, для поддержки и консультаций — ИИ-варианта.</p>',
     'Чем ИИ-бот отличается от сценарного?'),
    ("VNB-OG",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "vnedrenie-ii-v-biznes", "index.html"),
     '<meta property="og:title" content="ИИ-ассистент для компании: внедрение и автоматизация процессов | Коротков" />',
     '<meta property="og:title" content="Внедрение ИИ в бизнес: ИИ-агенты и ассистенты на заказ | Коротков" />',
     'og:title" content="Внедрение ИИ в бизнес: ИИ-агенты'),
    ("CB-OG",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "chat-bot-dlya-biznesa", "index.html"),
     '<meta property="og:title" content="Чат-бот для бизнеса: заявки, рассылки и поддержка | Коротков" />',
     '<meta property="og:title" content="ИИ-бот и чат-бот для бизнеса: разработка на заказ | Коротков" />',
     'og:title" content="ИИ-бот и чат-бот для бизнеса'),
    ("CB-JSONLD",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "chat-bot-dlya-biznesa", "index.html"),
     '"name":"Чат-бот для бизнеса: заявки, рассылки и поддержка | Коротков",',
     '"name":"ИИ-бот и чат-бот для бизнеса: разработка на заказ | Коротков",',
     '"name":"ИИ-бот и чат-бот для бизнеса: разработка на заказ | Коротков",'),
    ("SKR-TITLE",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "skripty-na-zakaz", "index.html"),
     '<title>Скрипты на заказ: написать скрипт для автоматизации | Помощь специалиста</title>',
     '<title>Скрипты на заказ: скрипты для автоматизации | Помощь специалиста</title>',
     '<title>Скрипты на заказ: скрипты для автоматизации'),
    ("SKR-OG",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "skripty-na-zakaz", "index.html"),
     'property="og:title" content="Скрипты на заказ: написать скрипт для автоматизации | Помощь специалиста"',
     'property="og:title" content="Скрипты на заказ: скрипты для автоматизации | Помощь специалиста"',
     'og:title" content="Скрипты на заказ: скрипты для автоматизации'),
    ("SKR-JSONLD",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "skripty-na-zakaz", "index.html"),
     '"name":"Скрипты на заказ: написать скрипт для автоматизации | Помощь специалиста"',
     '"name":"Скрипты на заказ: скрипты для автоматизации | Помощь специалиста"',
     '"name":"Скрипты на заказ: скрипты для автоматизации'),
    ("SKR-LEAD",
     os.path.join("uslugi", "programmirovanie-avtomatizaciya", "skripty-na-zakaz", "index.html"),
     'Я пишу небольшие скрипты под конкретную задачу: обработка файлов, сбор данных с сайтов, автоматизация рутины в таблицах и почте.',
     'Я пишу небольшие скрипты для автоматизации под конкретную задачу: обработка файлов, сбор данных с сайтов, автоматизация рутины в таблицах и почте.',
     'скрипты для автоматизации под конкретную задачу'),
    ("OBX-TITLE",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     '<title>Обмен 1С с Excel |',
     '<title>Загрузка из Excel в 1С: обмен данными |',
     '<title>Загрузка'),
    ("OBX-OG",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     'og:title" content="Обмен 1С с Excel |',
     'og:title" content="Загрузка из Excel в 1С: обмен данными |',
     'og:title" content="Загрузка'),
    ("OBX-JSONLD",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     '"name":"Обмен 1С с Excel |',
     '"name":"Загрузка из Excel в 1С: обмен данными |',
     '"name":"Загрузка из Excel'),
    ("OBX-OGD",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     'og:description" content="Обмен данными 1С с Excel: загрузка справочников и документов из Excel в 1С и выгрузка в Excel по шаблону.',
     'og:description" content="Загрузка из Excel в 1С: справочники и документы, обмен с Excel, выгрузка отчётов по шаблону.',
     'og:description" content="Загрузка из Excel в 1С: справочники'),
    ("OBX-DESC",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     '<meta name="description" content="Обмен данными 1С с Excel: загрузка справочников и документов из Excel в 1С и выгрузка в Excel по шаблону.',
     '<meta name="description" content="Загрузка из Excel в 1С: справочники и документы, обмен с Excel, выгрузка отчётов по шаблону.',
     '<meta name="description" content="Загрузка из Excel в 1С: справочники'),
    ("OBX-H1",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     '<h1 class="wp-block-post-title">Обмен данными 1С с Excel</h1>',
     '<h1 class="wp-block-post-title">Загрузка из Excel в 1С и обмен данными</h1>',
     'wp-block-post-title">Загрузка из Excel в 1С и обмен данными'),
    ("OBX-LEAD",
     'uslugi/1s-avtomatizaciya-ucheta/obmen-1c-excel/index.html',
     'переносятся в 1С и обратно вручную, — типовая и дорогая по времени.',
     'переносятся в 1С и обратно вручную, — типовая и дорогая по времени: загрузка из Excel в 1С — номенклатура, накладные, документы — повторяется неделями.',
     'загрузка из Excel в 1С — номенклатура'),
    ("API-TITLE",
     'uslugi/programmirovanie-avtomatizaciya/rabota-s-api/index.html',
     '<title>Интеграция API на заказ: обмен данными между сервисами |',
     '<title>Интеграция API: обмен данными между сервисами |',
     '<title>Интеграция API:'),
    ("API-OG",
     'uslugi/programmirovanie-avtomatizaciya/rabota-s-api/index.html',
     'og:title" content="Интеграция API на заказ: обмен данными между сервисами |',
     'og:title" content="Интеграция API: обмен данными между сервисами |',
     'og:title" content="Интеграция API:'),
    ("API-JSONLD",
     'uslugi/programmirovanie-avtomatizaciya/rabota-s-api/index.html',
     '"name":"Интеграция API на заказ: обмен данными между сервисами |',
     '"name":"Интеграция API: обмен данными между сервисами |',
     '"name":"Интеграция API: обмен'),
    ("API-OGD",
     'uslugi/programmirovanie-avtomatizaciya/rabota-s-api/index.html',
     'og:description" content="Интеграция API на заказ: обмен данными между CRM,',
     'og:description" content="Интеграция через API: обмен данными между CRM,',
     'og:description" content="Интеграция через API:'),
    ("API-DESC",
     'uslugi/programmirovanie-avtomatizaciya/rabota-s-api/index.html',
     '<meta name="description" content="Интеграция API на заказ: обмен данными между CRM,',
     '<meta name="description" content="Интеграция через API: обмен данными между CRM,',
     '<meta name="description" content="Интеграция через API:'),
    ("API-LEAD",
     'uslugi/programmirovanie-avtomatizaciya/rabota-s-api/index.html',
     'Интеграция API связывает две или несколько программ',
     'Интеграция через API связывает две или несколько программ',
     'Интеграция через API связывает'),
    ("CRM-TITLE",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     '<title>Интеграция сайта с CRM |',
     '<title>Интеграция CRM с сайтом: заявки без ручного переноса |',
     '<title>Интеграция CRM с сайтом'),
    ("CRM-OG",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     'og:title" content="Интеграция сайта с CRM |',
     'og:title" content="Интеграция CRM с сайтом: заявки без ручного переноса |',
     'og:title" content="Интеграция CRM'),
    ("CRM-JSONLD",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     '"name":"Интеграция сайта с CRM |',
     '"name":"Интеграция CRM с сайтом: заявки без ручного переноса |',
     '"name":"Интеграция CRM с сайтом'),
    ("CRM-OGD",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     'og:description" content="Интеграция сайта с CRM: заявки с форм попадают в CRM автоматически,',
     'og:description" content="Интеграция CRM с сайтом: заявки с форм попадают в CRM автоматически,',
     'og:description" content="Интеграция CRM с сайтом:'),
    ("CRM-DESC",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     '<meta name="description" content="Интеграция сайта с CRM: заявки с форм попадают в CRM автоматически,',
     '<meta name="description" content="Интеграция CRM с сайтом: заявки с форм попадают в CRM автоматически,',
     '<meta name="description" content="Интеграция CRM с сайтом:'),
    ("CRM-H1",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     '<h1 class="wp-block-post-title">Интеграция сайта с CRM: заявки без ручного переноса</h1>',
     '<h1 class="wp-block-post-title">Интеграция CRM с сайтом: заявки без ручного переноса</h1>',
     'wp-block-post-title">Интеграция CRM с сайтом'),
    ("CRM-LEAD",
     'uslugi/programmirovanie-avtomatizaciya/integraciya-s-crm/index.html',
     'Интеграция убирает этот этап: форма создаёт сделку',
     'Интеграция CRM с сайтом убирает этот этап: форма создаёт сделку',
     'Интеграция CRM с сайтом убирает'),
    ("IIDOK-TITLE",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     '<title>Нейросеть для обработки документов: автоматизация PDF и сканов |',
     '<title>Нейросеть для документов: обработка PDF и сканов |',
     '<title>Нейросеть для документов'),
    ("IIDOK-OG",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     'og:title" content="Нейросеть для обработки документов: автоматизация PDF и сканов |',
     'og:title" content="Нейросеть для документов: обработка PDF и сканов |',
     'og:title" content="Нейросеть для документов'),
    ("IIDOK-JSONLD",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     '"name":"Нейросеть для обработки документов: PDF и сканы |',
     '"name":"Нейросеть для документов: PDF и сканы |',
     '"name":"Нейросеть для документов: PDF'),
    ("IIDOK-OGD",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     'og:description" content="Обработка документов нейросетью: извлечение данных из PDF,',
     'og:description" content="Нейросеть для документов: извлечение данных из PDF,',
     'og:description" content="Нейросеть для документов:'),
    ("IIDOK-DESC",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     '<meta name="description" content="Обработка документов нейросетью: извлечение данных из PDF,',
     '<meta name="description" content="Нейросеть для документов: извлечение данных из PDF,',
     '<meta name="description" content="Нейросеть для документов:'),
    ("IIDOK-H1",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     '<h1 class="wp-block-post-title">Нейросеть для обработки документов: PDF, сканы, счета и накладные</h1>',
     '<h1 class="wp-block-post-title">Нейросеть для документов: PDF, сканы, счета и накладные</h1>',
     'wp-block-post-title">Нейросеть для документов'),
    ("IIDOK-LEAD",
     'uslugi/programmirovanie-avtomatizaciya/ii-avtomatizaciya-dokumenty/index.html',
     '<p class="wp-block-paragraph">Нейросеть для обработки документов помогает извлекать сведения',
     '<p class="wp-block-paragraph">Нейросеть для документов помогает извлекать сведения',
     'Нейросеть для документов помогает'),
]

for _tag, _pg, _old, _new, _idem in CONTENT_PATCHES:
    if not os.path.isfile(_pg):
        print(_tag + " PATCH: page missing:", _pg)
        continue
    _s = open(_pg, encoding="utf-8").read()
    if _idem in _s:
        print(_tag + " PATCH: already present, skip")
        continue
    if _s.count(_old) != 1:
        print(_tag + " PATCH: anchor count %d != 1 - SKIP" % _s.count(_old))
        continue
    open(_pg, "w", encoding="utf-8").write(_s.replace(_old, _new))
    print(_tag + " PATCH: applied")

# 21.12.2026 - BRAND SUFFIX: replace the "| Коротков" title suffix with
# "| Помощь специалиста" on all pages under /uslugi/ (titles, og:title,
# twitter:title, JSON-LD names). Idempotent by nature: after replacement the
# old pattern is gone. Footer copyright ("© 2026 Коротков Константин") does
# not match the pattern and stays untouched.
BRAND_OLD = " | Коротков"
BRAND_NEW = " | Помощь специалиста"
_brand_files = 0
_brand_subs = 0
if os.path.isdir("uslugi"):
    for _root, _dirs, _files in os.walk("uslugi"):
        for _fn in _files:
            if not _fn.endswith(".html"):
                continue
            _path = os.path.join(_root, _fn)
            try:
                _s = open(_path, encoding="utf-8").read()
            except Exception:
                continue
            _n = _s.count(BRAND_OLD)
            if not _n:
                continue
            open(_path, "w", encoding="utf-8").write(_s.replace(BRAND_OLD, BRAND_NEW))
            _brand_files += 1
            _brand_subs += _n
print("BRAND SUFFIX: replaced %d occurrence(s) in %d file(s) under uslugi/" % (_brand_subs, _brand_files))

# 22.12.2026 - 1C demand patches: loaded from a separate file copied to
# /tmp by the subprocess shim (this file must stay small for git push limits).
def _run_1c_patches():
    import importlib.util as _ilu
    import sys as _sysl
    try:
        spec = _ilu.spec_from_file_location("demand_patches_1c", "/tmp/1c_demand_patches_run.py")
        mod = _ilu.module_from_spec(spec)
        _sysl.modules["demand_patches_1c"] = mod
        spec.loader.exec_module(mod)
    except Exception as e:
        print("1C PATCHES FAIL: %r" % e)

_run_1c_patches()
