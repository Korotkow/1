#!/usr/bin/env python3
"""Publish the Alisa AI blog post to the static mirror."""
import base64
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."

SLUG = 'alisa-ai-dlya-biznesa'
TITLE = 'Алиса AI для бизнеса: как ИИ-ассистент берёт на себя работу с сайтом и рутиной'
OG_TITLE = 'Алиса AI для бизнеса: ИИ-ассистент для работы с сайтом и рутиной'
META_DESC = 'Алиса AI для бизнеса: чем ИИ-ассистент Яндекса отличается от обычной нейросети, что он умеет делать с сайтом, какие есть интеграции (Почта, Календарь, Диск, Трекер, Вики) и сколько стоит.'
OG_DESC = 'Чем Алиса AI для бизнеса отличается от обычной нейросети: работа с сайтом, интеграции с рабочими сервисами, цена и возможности.'
PUBLISHED = '2026-12-08T10:00:00+03:00'
MODIFIED = '2026-12-08T07:00:00+00:00'
PUBDATE_RSS = 'Tue, 08 Dec 2026 10:00:00 +0300'
VIDEO_URL = 'https://dzen.ru/video/watch/6b179eba317bf514a1b2b0ae'
OLD_SLUG = 'vps-dlya-biznesa-kak-vybrat'
from cover_alisa_b64_c1 import COVER_B64_C1
from cover_alisa_b64_c2 import COVER_B64_C2
from cover_alisa_b64_c3 import COVER_B64_C3
from cover_alisa_b64_c4 import COVER_B64_C4
COVER_B64 = COVER_B64_C1 + COVER_B64_C2 + COVER_B64_C3 + COVER_B64_C4

CONTENT_HTML = '<p>Малому бизнесу не нужен отдельный отдел для рутины: ответить на письмо, поправить текст на сайте, свести таблицу, найти документ, напоминать о встрече. Задачи мелкие, а времени на них уходит много — либо это время тратит сам владелец, либо дорого оплачиваемый сотрудник.</p>\n<p>Я — программист Константин Коротков — проверил на практике, как с этой рутиной справляется Алиса AI для бизнеса: ИИ-ассистент Яндекса, который работает не как обычный чат-бот, а как помощник с доступом к рабочим инструментам. В этой статье — что он умеет, где его возможности заканчиваются и сколько это стоит.</p>\n<h2 class="wp-block-heading">Чем Алиса AI для бизнеса отличается от обычной нейросети</h2>\n<p>Обычная нейросеть отвечает текстом: спросил — получил ответ — дальше сам копируешь, переносишь и делаешь. Это удобно, но работу она не снимает, а лишь ускоряет подготовку.</p>\n<p>Алиса AI для бизнеса устроена иначе. Она работает в контексте вашей организации: подключены Почта, Календарь, Диск, Трекер и Вики, есть система плагинов и режим «Действуй!», в котором ассистент выполняет задачу сам, а не объясняет, как вы бы её сделали. Плюс базы знаний — справочные документы организации, по которым ассистент отвечает без риска придумать лишнего.</p>\n<p>На практике это значит: ассистент видит ваши письма, задачи и файлы и может действовать по ним, а не только отвечать на вопросы.</p>\n<h2 class="wp-block-heading">Что Алиса умеет делать с сайтом</h2>\n<p>На собственном сайте я прогнал типовые задачи, которые обычно просят сделать фрилансеру или которые владелец тащит на себе:</p>\n<ul>\n<li>переписать и упростить тексты страниц, убрать канцелярит;</li>\n<li>подготовить описания услуг и статьи под поисковые запросы;</li>\n<li>разобрать документы и таблицы, вытащить нужные данные;</li>\n<li>собрать тексты для писем, объявлений и соцсетей.</li>\n</ul>\n<p>Всё это делается обычной командой в чате. Устанавливать что-то на сайт не нужно: ассистент работает с материалами, которые вы ему даёте, — текстами, файлами, ссылками.</p>\n<p>Живой пример — в видео: показываю работу с сайтом напрямую: <a href="https://dzen.ru/video/watch/6b179eba317bf514a1b2b0ae" target="_blank" rel="noopener">ролик на Дзене</a>.</p>\n<h2 class="wp-block-heading">Интеграции, которые делают ассистента полезным</h2>\n<p>Самая сильная сторона тарифа — не сами ответы, а связка с рабочими сервисами:</p>\n<ul>\n<li><strong>Почта</strong> — разбор входящих, черновики ответов;</li>\n<li><strong>Календарь</strong> — встречи, напоминания, поиск свободного времени;</li>\n<li><strong>Диск</strong> — работа с документами и файлами;</li>\n<li><strong>Трекер</strong> — задачи и статусы;</li>\n<li><strong>Вики</strong> — внутренняя база знаний, регламенты и инструкции;</li>\n<li><strong>плагины</strong> — расширения под конкретные сервисы;</li>\n<li><strong>базы знаний</strong> — свои документы, на которые ассистент опирается в ответах.</li>\n</ul>\n<p>Для владельца бизнеса это выглядит так: вместо десяти вкладок и переключений — один чат, куда можно принести задачу и получить готовый результат.</p>\n<h2 class="wp-block-heading">Чего ждать не стоит</h2>\n<p>Честный блок, без которого такие статьи обычно страдают:</p>\n<ul>\n<li>Алиса не заменит разработчика, если нужно менять структуру сайта, верстать новые страницы или править код. Сложные и нестандартные задачи по-прежнему остаются на человеке.</li>\n<li>Как с любой нейросетью: факты в готовых текстах проверяйте перед публикацией. ИИ умеет уверенно ошибаться.</li>\n<li>Результат зависит от того, как поставлена задача. Точная формулировка — половина успеха.</li>\n</ul>\n<p>Зато рутину — переписать, поискать, свести, напомнить, подготовить — ассистент снимает почти полностью.</p>\n<h2 class="wp-block-heading">Сколько стоит</h2>\n<p>Тариф «Алиса AI для бизнеса» — 1199 ₽ в месяц за сотрудника, подключать можно до 250 человек. Для сравнения: даже частичный найм на те же задачи обходится кратно дороже, и подписка окупается за дни, а не за месяцы.</p>\n<h2 class="wp-block-heading">Бонус: партнёрская программа Яндекс 360</h2>\n<p>У Яндекса есть партнёрская программа по Яндекс 360 для бизнеса: за приведённую организацию платят 20% от всех её платежей за первый год. Программа подключается в Яндекс Дистрибуции. Если вы консультант, бухгалтер или работаете с малым бизнесом — это готовый источник дохода на ваших же клиентах.</p>\n<h2 class="wp-block-heading">Где я и чем помогу</h2>\n<p>Я делаю сайты, которые удобно поддерживать: быстрый код без конструкторов, SEO-структура под поисковые запросы, автопубликации и интеграции. Помогу и настроить работу так, чтобы рутина занимала минимум времени — от парсинга данных до чат-ботов и автоматизации.</p>\n<p>Пишите через <a href="/contacts/">форму контактов</a> на сайте ipkorotkov.online.</p>\n'


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()

def wr(p, s):
    path = os.path.join(ROOT, p)
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)

def sub1(s, old, new, label):
    n = s.count(old)
    if n != 1:
        raise AssertionError("anchor %r found %d times (expected 1)" % (label, n))
    return s.replace(old, new, 1)

def exists(p):
    return os.path.isfile(os.path.join(ROOT, p))

OLD_TITLE = "VPS для бизнеса: как выбрать сервер и не переплатить"
OLD_META_DESC = "Как выбрать VPS для бизнеса: когда обычного хостинга мало, какие характеристики важны (CPU, RAM, SSD, локация), сколько стоит и что настроить сразу после покупки."
OLD_OG_DESC = "Когда сайту и сервисам нужен VPS: ресурсы, локация, цена, безопасность. Практичный разбор выбора без переплаты."
OLD_PUBLISHED = "2026-12-07T19:00:00+03:00"
OLD_MODIFIED = "2026-12-07T16:00:00+00:00"
OLD_IMG_ALT = "VPS для бизнеса: серверные стойки и выбор конфигурации"
OLD_FEED_LINK = ('<link rel="alternate" type="application/rss+xml" title="Услуги программиста &raquo; Лента комментариев к &laquo;VPS для бизнеса: как выбрать сервер и не переплатить&raquo;" href="https://ipkorotkov.online/blog/vps-dlya-biznesa-kak-vybrat/feed/" />')
NEW_FEED_LINK = ('<link rel="alternate" type="application/rss+xml" title="Услуги программиста &raquo; Лента комментариев к &laquo;Алиса AI для бизнеса: как ИИ-ассистент берёт на себя работу с сайтом и рутиной&raquo;" href="https://ipkorotkov.online/blog/alisa-ai-dlya-biznesa/feed/" />')
BASE = "https://ipkorotkov.online"

# 1. build post page from the VPS template
page = rd(os.path.join("blog", OLD_SLUG, "index.html"))
CSTART = '<div class="entry-content alignfull wp-block-post-content has-global-padding is-layout-constrained wp-block-post-content-is-layout-constrained">'
if page.count(CSTART) != 1:
    raise SystemExit("entry-content anchor not unique")
i = page.index(CSTART) + len(CSTART)
j = page.index("<!--[googlesitekit-end-of-content]-->", i)
page = page[:i] + "\n" + CONTENT_HTML + "\n\n" + page[j:]

# rebuild "Больше записей" (VPS first, drop the oldest)
LI_RE = re.compile(r'<li class="wp-block-post post-\d+ post type-post[^"]*">.*?</li>', re.S)
UL_START = '<ul class="alignfull wp-block-post-template'
if page.count(UL_START) != 1:
    raise SystemExit("query list anchor not unique")
ul_s = page.index(UL_START)
ul_e = page.index("</ul>", ul_s) + len("</ul>")
lis = LI_RE.findall(page[ul_s:ul_e])
if len(lis) != 4:
    raise SystemExit("expected 4 posts in query list, got %d" % len(lis))
by_slug = {}
for li in lis:
    for slug in ("vps-dlya-biznesa-kak-vybrat", "kartochki-tovarov-dlya-marketpleysov", "chto-oformit-pered-poletami-drona"):
        if slug in li:
            by_slug[slug] = li
if len(by_slug) != 3:
    raise SystemExit("query list items not recognised: %s" % sorted(by_slug))
new_ul = (UL_START + by_slug["vps-dlya-biznesa-kak-vybrat"] + by_slug["kartochki-tovarov-dlya-marketpleysov"]
          + by_slug["chto-oformit-pered-poletami-drona"] + "</ul>")
page = page[:ul_s] + new_ul + page[ul_e:]

# 2. head replacements
NEW_FULL = BASE + "/blog/" + SLUG + "/"
OLD_FULL = BASE + "/blog/" + OLD_SLUG + "/"
page = sub1(page, '<title>' + OLD_TITLE + ' | Коротков</title>', '<title>' + TITLE + ' | Коротков</title>', "title")
page = sub1(page, 'content="' + OLD_META_DESC + '"', 'content="' + META_DESC + '"', "meta description")
page = sub1(page, '<link rel="canonical" href="' + OLD_FULL + '" />', '<link rel="canonical" href="' + NEW_FULL + '" />', "canonical")
page = sub1(page, 'og:title" content="' + OLD_TITLE + '"', 'og:title" content="' + OG_TITLE + '"', "og:title")
page = sub1(page, 'og:description" content="' + OLD_OG_DESC + '"', 'og:description" content="' + OG_DESC + '"', "og:description")
page = sub1(page, 'og:url" content="' + OLD_FULL + '"', 'og:url" content="' + NEW_FULL + '"', "og:url")
page = sub1(page, 'article:published_time" content="' + OLD_PUBLISHED + '"', 'article:published_time" content="' + PUBLISHED + '"', "published_time")
page = sub1(page, 'article:modified_time" content="' + OLD_MODIFIED + '"', 'article:modified_time" content="' + MODIFIED + '"', "modified_time")
page = sub1(page, 'og:image" content="' + OLD_FULL + 'cover.webp"', 'og:image" content="' + NEW_FULL + 'cover.webp"', "og:image")
page = sub1(page, 'og:image:height" content="750"', 'og:image:height" content="675"', "og:image:height")
page = sub1(page, OLD_FEED_LINK, NEW_FEED_LINK, "feed comment link")
page = sub1(page, "<link rel='dns-prefetch' href='//www.googletagmanager.com' />", '', "dns-prefetch googletagmanager")
page = sub1(page, '<img width="1200" height="750" src="' + OLD_FULL + 'cover.webp"',
            '<img width="1200" height="675" src="' + NEW_FULL + 'cover.webp"', "featured img")
page = sub1(page, 'srcset="' + OLD_FULL + 'cover.webp 1200w"', 'srcset="' + NEW_FULL + 'cover.webp 1200w"', "srcset")
page = sub1(page, 'alt="' + OLD_IMG_ALT + '"', 'alt="Обложка статьи: ' + TITLE + '"', "featured alt")
page = sub1(page, 'aspect-ratio:3/2;', 'aspect-ratio:16/9;', "featured aspect-ratio")
page = sub1(page, '<h1 class="wp-block-post-title">' + OLD_TITLE + '</h1>', '<h1 class="wp-block-post-title">' + TITLE + '</h1>', "h1")

# 3. schema graph
SCHEMA_S = '<script type="application/ld+json" class="yoast-schema-graph">'
a = page.index(SCHEMA_S) + len(SCHEMA_S)
b = page.index('</script>', a)
ORG_ID = BASE + "/#organization"
ORG = {"@type": "Organization", "@id": ORG_ID, "name": "Программист", "url": BASE + "/",
       "logo": {"@type": "ImageObject", "inLanguage": "ru-RU", "@id": BASE + "/#/schema/logo/image/",
                "url": BASE + "/wp-content/uploads/2026/11/browser_1217683.png",
                "contentUrl": BASE + "/wp-content/uploads/2026/11/browser_1217683.png",
                "width": 512, "height": 512, "caption": "Программист"},
       "image": {"@id": BASE + "/#/schema/logo/image/"}}
GRAV = "https://secure.gravatar.com/avatar/634521e6b14bd70f8a821bc8c1eef82ab3fd9a5a811ccc3bfb4da8eeb1691636?s=96&amp;d=mm&amp;r=g"
PERSON = {"@type": "Person", "@id": BASE + "/#/schema/person/7a68f3285a7a140ff2f615a3a275892e",
          "name": "admin", "image": {"@type": "ImageObject", "inLanguage": "ru-RU", "@id": GRAV, "url": GRAV, "contentUrl": GRAV, "caption": "admin"},
          "sameAs": ["https://ipkorotkov.online"], "url": BASE + "/author/admin/"}
WEBSITE = {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "Услуги программиста", "description": "",
           "publisher": {"@id": ORG_ID},
           "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": BASE + "/?s={search_term_string}"},
                               "query-input": {"@type": "PropertyValueSpecification", "valueRequired": True, "valueName": "search_term_string"}},
           "inLanguage": "ru-RU"}
POST_URL = NEW_FULL
IMG_OBJ = {"@type": "ImageObject", "inLanguage": "ru-RU", "@id": POST_URL + "#primaryimage",
           "url": NEW_FULL + "cover.webp", "contentUrl": NEW_FULL + "cover.webp",
           "width": 1200, "height": 675, "caption": "Обложка статьи: " + OG_TITLE}
ARTICLE = {"@type": "Article", "@id": POST_URL + "#article", "isPartOf": {"@id": POST_URL},
           "author": {"name": "admin", "@id": BASE + "/#/schema/person/7a68f3285a7a140ff2f615a3a275892e"},
           "headline": TITLE, "datePublished": PUBLISHED, "dateModified": MODIFIED,
           "mainEntityOfPage": {"@id": POST_URL}, "wordCount": 595, "commentCount": 0,
           "publisher": {"@id": ORG_ID}, "image": {"@id": POST_URL + "#primaryimage"},
           "thumbnailUrl": NEW_FULL + "cover.webp", "articleSection": ["ИТ"], "inLanguage": "ru-RU",
           "potentialAction": [{"@type": "CommentAction", "name": "Comment", "target": POST_URL + "#respond"}]}
WEBPAGE = {"@type": "WebPage", "@id": POST_URL, "url": POST_URL, "name": TITLE,
           "isPartOf": {"@id": BASE + "/#website"},
           "primaryImageOfPage": {"@id": POST_URL + "#primaryimage"}, "image": {"@id": POST_URL + "#primaryimage"},
           "thumbnailUrl": NEW_FULL + "cover.webp", "datePublished": PUBLISHED, "dateModified": MODIFIED,
           "description": META_DESC, "breadcrumb": {"@id": POST_URL + "#breadcrumb"}, "inLanguage": "ru-RU",
           "potentialAction": [{"@type": "ReadAction", "target": [POST_URL]}]}
BREADCRUMB = {"@type": "BreadcrumbList", "@id": POST_URL + "#breadcrumb",
              "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Главная страница", "item": BASE + "/"},
                                  {"@type": "ListItem", "position": 2, "name": "Обновления", "item": BASE + "/blog/"},
                                  {"@type": "ListItem", "position": 3, "name": TITLE}]}
schema = json.dumps({"@context": "https://schema.org", "@graph": [ARTICLE, WEBPAGE, IMG_OBJ, BREADCRUMB, WEBSITE, ORG, PERSON]},
                    ensure_ascii=False, separators=(",", ":"))
page = page[:a] + schema + page[b:]

# 4. cover
if not exists(os.path.join("blog", SLUG, "cover.webp")):
    os.makedirs(os.path.join(ROOT, "blog", SLUG), exist_ok=True)
    with open(os.path.join(ROOT, "blog", SLUG, "cover.webp"), "wb") as f:
        f.write(base64.b64decode(COVER_B64))
    print("cover written")

wr(os.path.join("blog", SLUG, "index.html"), page)
print("post page written: %d chars" % len(page))

# 5. blog/index.html card
CARD_URL = NEW_FULL
card = ('\n<li class="wp-block-post post type-post status-publish format-standard has-post-thumbnail">\n'
        '\t\t\t\n\t\t\t<div class="wp-block-group has-global-padding is-layout-constrained wp-container-core-group-is-layout-bf39160e '
        'wp-block-group-is-layout-constrained" style="border-color:#e5eaf0;border-width:1px;border-radius:16px;padding-top:0;'
        'padding-right:0;padding-bottom:var(--wp--preset--spacing--40);padding-left:0">\n'
        '\t\t\t\t<figure class="wp-block-post-featured-image"><a href="' + CARD_URL + '" target="_self" >'
        '<img width="1200" height="675" src="' + CARD_URL + 'cover.webp" class="attachment-post-thumbnail size-post-thumbnail wp-post-image" '
        'alt="Обложка статьи: ' + TITLE + '" style="border-top-left-radius:16px;border-top-right-radius:16px;'
        'border-bottom-left-radius:0px;border-bottom-right-radius:0px;aspect-ratio:16/9;width:100%;object-fit:cover;" '
        'decoding="async" loading="lazy" /></a></figure>\n'
        '\t\t\t\t\n\t\t\t\t<div class="wp-block-group has-global-padding is-layout-constrained wp-container-core-group-is-layout-418d1e29 '
        'wp-block-group-is-layout-constrained" style="padding-left:var(--wp--preset--spacing--40);padding-right:var(--wp--preset--spacing--40)">\n'
        '\t\t\t\t\t<h2 style="color:#172033;line-height:1.3" class="wp-block-post-title has-text-color has-large-font-size">'
        '<a href="' + CARD_URL + '" target="_self" >' + TITLE + '</a></h2>\n'
        '\t\t\t\t\t<div style="color:#536174;font-size:14px;line-height:1.6" class="wp-block-post-excerpt has-text-color">'
        '<p class="wp-block-post-excerpt__excerpt">' + OG_DESC + '</p>'
        '<p class="wp-block-post-excerpt__more-text"><a class="wp-block-post-excerpt__more-link" href="' + CARD_URL + '">Читать далее</a></p></div>\n'
        '\t\t\t\t</div>\n\t\t\t\n\t\t\t</div>\n\t\t\n\t\t</li>')
if "alisa-ai-dlya-biznesa" not in rd("blog/index.html"):
    bi = rd("blog/index.html")
    bi = sub1(bi, "<!-- fresh-posts-top -->\n", "<!-- fresh-posts-top -->\n" + card, "blog card insert")
    wr("blog/index.html", bi)
    print("blog card inserted")
else:
    print("blog card already present")

# 6. homepage "Новые материалы"
if "alisa-ai-dlya-biznesa" not in rd("index.html"):
    h = rd("index.html")
    home_card = ('<article class="new-article"><a href="' + CARD_URL + '"><img src="' + CARD_URL + 'cover.webp" '
                 'alt="Обложка статьи: ' + TITLE + '" loading="lazy"></a><h3><a href="' + CARD_URL + '">' + TITLE + '</a></h3>'
                 '<p>' + OG_DESC + '</p><a href="' + CARD_URL + '">Читать статью →</a></article>')
    GRID = '<section class="new-articles"><h2>Новые материалы</h2><div class="new-articles-grid">'
    if h.count(GRID) != 1:
        raise SystemExit("home grid anchor not unique")
    h = h.replace(GRID, GRID + home_card, 1)
    if "vygruzka-dannyh-iz-1c" in h:
        k = h.index("vygruzka-dannyh-iz-1c")
        art_s = h.rindex('<article class="new-article">', 0, k)
        art_e = h.index("</article>", k) + len("</article>")
        h = h[:art_s] + h[art_e:]
        print("home: dropped 1c card")
    wr("index.html", h)
    print("home teasers updated")
else:
    print("home teasers already present")

# --- apply the unified dark theme (idempotent) ----------------------------
# Runs right after the post page, blog card and homepage teasers are done
# (before feeds/sitemap): theme applies to every .html page even if a later
# step fails. Copies assets/dark-neon.css into gh-pages and injects the
# <link> before </head> on every .html page. A failure must not break the
# mirror commit: the theme is additive and pages keep working without it.
try:
    import subprocess as _sp
    _theme = os.path.join("main-repo", "scripts", "apply_dark_theme.py")
    _t = _sp.run([sys.executable, _theme], capture_output=True, text=True)
    print(_t.stdout)
    if _t.stderr:
        print(_t.stderr)
    if _t.returncode != 0:
        print("DARK THEME APPLY FAIL rc=%s" % _t.returncode)
except Exception as e:
    print("DARK THEME APPLY FAIL: %s" % e)

# 7. feeds
item = ('<item><title>' + TITLE + '</title><link>' + CARD_URL + '</link><guid isPermaLink="true">' + CARD_URL
        + '</guid><pubDate>' + PUBDATE_RSS + '</pubDate><description>' + OG_DESC
        + '</description><enclosure url="' + CARD_URL + 'cover.webp" type="image/webp"/><content:encoded><![CDATA[\n'
        + CONTENT_HTML + ']]></content:encoded><media:content url="' + CARD_URL + 'cover.webp" medium="image"/></item>')
for feed in ("feed/dzen.xml", "feed/dzen"):
    if exists(feed) and "alisa-ai-dlya-biznesa" not in rd(feed):
        s = rd(feed)
        s = sub1(s, "<ttl>60</ttl>", "<ttl>60</ttl>" + item, "feed item insert " + feed)
        OLD_LBD = "<lastBuildDate>Sun, 07 Dec 2026 19:00:00 +0300</lastBuildDate>"
        if OLD_LBD in s:
            s = sub1(s, OLD_LBD, "<lastBuildDate>" + PUBDATE_RSS + "</lastBuildDate>", "feed lastBuildDate " + feed)
        else:
            # Дата могла быть обновлена вручную — меняем свободно, без abort.
            _m = re.search(r"<lastBuildDate>[^<]+</lastBuildDate>", s)
            if _m:
                s = s[:_m.start()] + "<lastBuildDate>" + PUBDATE_RSS + "</lastBuildDate>" + s[_m.end():]
                print("feed lastBuildDate replaced (free-form):", feed)
            else:
                print("SKIP feed lastBuildDate:", feed)
        wr(feed, s)
        print("feed updated:", feed)

# 8. post-sitemap.xml
if exists("post-sitemap.xml") and "alisa-ai-dlya-biznesa" not in rd("post-sitemap.xml"):
    sm = rd("post-sitemap.xml")
    url_block = ('\n\t<url>\n\t\t<loc>' + CARD_URL + '</loc>\n\t\t<lastmod>' + MODIFIED + '</lastmod>\n'
                 '\t\t<image:image>\n\t\t\t<image:loc>' + CARD_URL + 'cover.webp</image:loc>\n\t\t</image:image>\n\t</url>\n')
    sm = sm.replace("</urlset>", url_block + "</urlset>", 1)
    wr("post-sitemap.xml", sm)
    print("post-sitemap updated")

print("ALISA POST OK")
