# --- AJAX form handler: submit contact-form-modern in place (no redirect) ---
FORM_AJAX_JS = (
    '<script data-cfajax="v36">\n'
    '(function(){function init(){var f=document.querySelector(\'form.contact-form-modern\');if(!f||f.getAttribute(\'data-ajax-on\'))return;f.setAttribute(\'data-ajax-on\',\'1\');f.addEventListener(\'submit\',function(e){if(f.getAttribute(\'data-native\'))return;e.preventDefault();var btn=f.querySelector(\'.cf-submit\');var txt=btn?btn.innerHTML:\'\';if(btn){btn.disabled=true;btn.innerHTML=\'Отправляем…\';}var fl=f.querySelector(\'input[type=file]\');if(fl&&fl.files&&fl.files.length>0){f.setAttribute(\'data-native\',\'1\');f.submit();return;}var payload={};var fd=new FormData(f);fd.forEach(function(v,k){if(typeof v===\'string\')payload[k]=v;});var hint=null;var hTimer=setTimeout(function(){hint=document.createElement(\'div\');hint.className=\'cf-slow\';hint.style.cssText=\'margin-top:14px;color:#53677b;font-size:13px;line-height:1.5\';hint.innerHTML=\'Заявка всё ещё отправляется… если ждать не хочется, продублируйте в <a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Telegram</a>.\';f.appendChild(hint);},8000);var ctl=(\'AbortController\' in window)?new AbortController():null;var timer=ctl?setTimeout(function(){ctl.abort();},45000):null;fetch(\'https://formsubmit.co/ajax/tochka_rosta24@list.ru\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\',\'Accept\':\'application/json\'},body:JSON.stringify(payload)}).then(function(r){try{return r.json();}catch(err){return {};}}).then(function(d){if(timer)clearTimeout(timer);if(hTimer)clearTimeout(hTimer);if(hint&&hint.parentNode)hint.parentNode.removeChild(hint);var ok=d&&(d.success===\'true\'||d.success===true);if(ok){while(f.firstChild)f.removeChild(f.firstChild);var box=document.createElement(\'div\');box.className=\'cf-ok\';box.innerHTML=\'<h3>Заявка получена</h3><p>Спасибо! Мы свяжемся с вами по указанным контактам.</p>\';f.appendChild(box);}else{if(btn){btn.disabled=false;btn.innerHTML=txt;}var warn=document.createElement(\'div\');warn.className=\'cf-err\';warn.style.cssText=\'margin-top:14px;color:#8a3324;font-size:14px;line-height:1.5\';warn.innerHTML=\'Не удалось подтвердить отправку. Продублируйте заявку в <a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Telegram</a> или на почту tochka_rosta24@list.ru.\';f.appendChild(warn);}}).catch(function(){if(timer)clearTimeout(timer);if(hTimer)clearTimeout(hTimer);if(hint&&hint.parentNode)hint.parentNode.removeChild(hint);if(btn){btn.disabled=false;btn.innerHTML=txt;}var warn=document.createElement(\'div\');warn.className=\'cf-err\';warn.style.cssText=\'margin-top:14px;color:#8a3324;font-size:14px;line-height:1.5\';warn.innerHTML=\'Похоже, сервис отправки не ответил. Продублируйте заявку в <a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Telegram</a> или на почту tochka_rosta24@list.ru.\';f.appendChild(warn);});});}if(document.readyState===\'loading\'){document.addEventListener(\'DOMContentLoaded\',init);}else{init();}})();\n'
    '</script>'
)
RE_CFAJAX_OLD = re.compile(r"<script data-cfajax=\"\w+\">.*?</script>\s*", re.I | re.S)
form_ajax_injected = 0
ajax_replaced = 0
for f in html_files:
    if not os.path.isfile(f):
        continue
    with open(f, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    s, n_old = RE_CFAJAX_OLD.subn("", s)
    ajax_replaced += n_old
    if "contact-form-modern" not in s or "data-cfajax=\"v36\"" in s:
        continue
    j = s.rfind("</body>")
    if j == -1:
        continue
    s = s[:j] + FORM_AJAX_JS + "\n" + s[j:]
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(s)
    form_ajax_injected += 1
print("AJAX form handler replaced: %d old, injected: %d page(s)" % (ajax_replaced, form_ajax_injected))

# --- publish service page: Таргетированная реклама ВКонтакте (target-vk) ---
NEW_DATE_TV = '2026-12-19T19:45:00+00:00'
TV_SLUG, TV_CAT, TV_CAT_NAME = 'target-vk', 'sozdanie-sajtov', 'Создание сайтов и WordPress'
TV_URL = 'https://ipkorotkov.online/uslugi/' + TV_CAT + '/' + TV_SLUG + '/'
TV_TITLE = 'Таргетированная реклама ВКонтакте: настройка на заказ | Коротков'
TV_DESC = 'Настройка таргетированной рекламы ВКонтакте на заказ: аудитории, креативы, запуск и отчёт. Для малого бизнеса и локальных услуг. Цена и срок — до старта.'
TV_H1 = 'Таргетированная реклама ВКонтакте на заказ'
TV_PAGE = os.path.join('uslugi', TV_CAT, TV_SLUG, 'index.html')

def _load_body():
    try:
        _bf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'publish_target_vk_body.py')
        _g = {}
        exec(compile(open(_bf, encoding='utf-8').read(), _bf, 'exec'), _g)
        return _g['BODY']
    except Exception as _e:
        print('TARGET-VK: body module load FAIL: %r' % _e)
        return None

TV_BODY = _load_body()
def _tv_rep(text, old, new, n):
    cnt = text.count(old)
    if cnt != n:
        raise RuntimeError('anchor count %d != %d for %r' % (cnt, n, old[:60]))
    return text.replace(old, new)

if TV_BODY:
    try:
        if os.path.isfile(TV_PAGE) and (TV_CAT + '/' + TV_SLUG) in open(TV_PAGE, encoding='utf-8', errors='replace').read():
            print('TARGET-VK: page already present, skip')
        else:
            _src = open(os.path.join('uslugi', 'sozdanie-sajtov', 'tehnicheskaya-seo-nastrojka', 'index.html'), encoding='utf-8').read()
            _s = _src
            _s = _tv_rep(_s, 'sozdanie-sajtov/tehnicheskaya-seo-nastrojka', TV_CAT + '/' + TV_SLUG, 2)
            _s = _tv_rep(_s, 'sozdanie-sajtov' + chr(92) + '/' + 'tehnicheskaya-seo-nastrojka', TV_CAT + chr(92) + '/' + TV_SLUG, 5)
            _s = _tv_rep(_s, '2026-11-24T22:12:52+00:00', NEW_DATE_TV, 1)
            _s = _tv_rep(_s, '2026-11-29T13:09:49+00:00', NEW_DATE_TV, 2)
            _s = _tv_rep(_s, 'Базовая техническая SEO-настройка WordPress | Коротков', TV_TITLE, 3)
            _s = _tv_rep(_s, 'Базовая проверка WordPress: robots.txt, sitemap, Title, Description, canonical, robots и внутренние ссылки. Без обещаний позиций и массовой индексации.', TV_DESC, 3)
            _s = _tv_rep(_s, 'Техническая SEO-настройка сайта и подготовка к индексации', TV_H1, 2)
            _s = _tv_rep(_s, '<meta property="og:site_name" content="Услуги программиста" />', '<meta property="og:site_name" content="Услуги программиста" />' + chr(10) + '<meta property="og:image" content="https://ipkorotkov.online/covers/cover-analytics.webp">', 1)
            _start = '<div class="entry-content alignfull wp-block-post-content has-global-padding is-layout-constrained wp-block-post-content-is-layout-constrained">' + chr(10)
            _end = chr(10) + '</div>' + chr(10) + chr(9) + '</div>' + chr(10) + chr(9) + chr(10) + '</main>'
            _i = _s.index(_start) + len(_start)
            _j = _s.index(_end, _i)
            _s = _s[:_i] + TV_BODY + _s[_j:]
            os.makedirs(os.path.dirname(TV_PAGE), exist_ok=True)
            with open(TV_PAGE, 'w', encoding='utf-8') as _fh:
                _fh.write(_s)
            print('TARGET-VK: page built (%d bytes)' % len(_s))
            # каталог: li после «Настройка Яндекс Директа для малого бизнеса»
            _cat_file = 'uslugi/index.html'
            _c = open(_cat_file, encoding='utf-8').read()
            _li_tv = '<li><a href="/uslugi/' + TV_CAT + '/' + TV_SLUG + '/">Таргетированная реклама ВКонтакте</a></li>'
            if _li_tv not in _c:
                _old_li = '<li><a href="/uslugi/sozdanie-sajtov/nastrojka-yandex-direct/">Настройка Яндекс Директа для малого бизнеса</a></li>'
                _n = _c.count(_old_li)
                if _n != 1:
                    raise RuntimeError('catalog anchor count=%d' % _n)
                _c = _c.replace(_old_li, _old_li + _li_tv)
                with open(_cat_file, 'w', encoding='utf-8') as _fh:
                    _fh.write(_c)
                print('TARGET-VK: catalog link added')
            else:
                print('TARGET-VK: catalog link already present')
            # категория sozdanie-sajtov: li после SEO-продвижения
            _catpage = 'uslugi/sozdanie-sajtov/index.html'
            if os.path.isfile(_catpage):
                _cp = open(_catpage, encoding='utf-8').read()
                if _li_tv not in _cp:
                    _old_li2 = '<li><a href="/uslugi/sozdanie-sajtov/seo-prodvizhenie-sajta/">SEO-продвижение сайта</a> — запросы, контент и аналитика: от аудита до накопления позиций.</li>'
                    if _cp.count(_old_li2) == 1:
                        _cp = _cp.replace(_old_li2, _old_li2 + _li_tv)
                        with open(_catpage, 'w', encoding='utf-8') as _fh:
                            _fh.write(_cp)
                        print('TARGET-VK: category link added')
                    else:
                        print('TARGET-VK: category anchor not found (count=%d), skipping category patch' % _cp.count(_old_li2))
                else:
                    print('TARGET-VK: category link already present')
            # post-sitemap.xml: добавить URL
            _smf = 'post-sitemap.xml'
            _sm = open(_smf, encoding='utf-8').read()
            if TV_URL in _sm:
                print('TARGET-VK: post-sitemap already has URL')
            else:
                _blk = (chr(10) + chr(9) + '<url>' + chr(10) + chr(9) * 2 + '<loc>' + TV_URL + '</loc>'
                        + chr(10) + chr(9) * 2 + '<lastmod>' + NEW_DATE_TV + '</lastmod>' + chr(10) + chr(9) + '</url>' + chr(10))
                _idx = _sm.find('</urlset>')
                _sm = _sm[:_idx] + _blk + _sm[_idx:]
                with open(_smf, 'w', encoding='utf-8') as _fh:
                    _fh.write(_sm)
                print('TARGET-VK: post-sitemap URL added')
    except Exception as _e:
        print('TARGET-VK FAIL: %r' % _e)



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
    _g = {}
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
    (CATPAGE, '<ul class="wp-block-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайта или лендинга на WordPress</a> — структура страниц, оформление и согласованные функции.</li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a> — одностраничный сайт под задачу: оффер, заявки, мобильная версия и Метрика.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка WordPress на хостинге</a> — первичная настройка и проверка запуска.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и HTTPS</a> — подключение домена к хостингу и проверка сертификата.</li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a> — от структуры страниц до технической настройки и запуска.</li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a> — каталог, карточки товаров, корзина и оформление заказов.</li></ul>', '<ul class="wp-block-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайта или лендинга на WordPress</a> — структура страниц, оформление и согласованные функции.</li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a> — от структуры страниц до технической настройки и запуска.</li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a> — одностраничный сайт под задачу: оффер, заявки, мобильная версия и Метрика.</li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a> — каталог, карточки товаров, корзина и оформление заказов.</li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a> — каталог, интеграция с 1С и корпоративный сайт на полноценной CMS.</li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a> — быстрый запуск лендинга или визитки на конструкторе.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка WordPress на хостинге</a> — первичная настройка и проверка запуска.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и HTTPS</a> — подключение домена к хостингу и проверка сертификата.</li></ul>', 1, 'CAT UL1'),
    (CATINDEX, '01 · САЙТЫ И WORDPRESS', '01 · САЙТЫ', 1, 'CATIDX KICKER'),
    (CATINDEX, 'Разработка сайтов и лендингов, установка и настройка WordPress, исправление ошибок, доработка темы, адаптация мобильной версии и базовая техническая подготовка.', 'Разработка сайтов и лендингов на WordPress, Bitrix и Tilda, исправление ошибок, доработка темы, адаптация мобильной версии и базовая техническая подготовка.', 1, 'CATIDX DESC'),
    (CATINDEX, '<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайтов и лендингов на WordPress</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка и настройка WordPress на хостинге</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и SSL-сертификата</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-bazy-dannyh-wordpress/">Настройка подключения WordPress к базе данных</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotki-i-lechenie-wordpress/">Доработка WordPress и исправление ошибок</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotka-temy-wordpress-dizajn/">Доработка темы WordPress под дизайн сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/adaptaciya-wordpress-dlya-mobilnyh/">Адаптация сайта WordPress для мобильных устройств</a></li><li><a href="/uslugi/sozdanie-sajtov/uskorenie-wordpress/">Ускорение сайта WordPress и оптимизация загрузки</a></li><li><a href="/uslugi/sozdanie-sajtov/tehnicheskaya-seo-nastrojka/">Техническая SEO-настройка сайта</a></li></ul>', '<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайтов и лендингов на WordPress</a></li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a></li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a></li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a></li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a></li></ul>', 1, 'CATIDX TOP-UL'),
    (CATINDEX, '<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайтов и лендингов на WordPress</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка и настройка WordPress на хостинге</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и SSL-сертификата</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-bazy-dannyh-wordpress/">Настройка подключения WordPress к базе данных</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotki-i-lechenie-wordpress/">Доработка WordPress и исправление ошибок</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotka-temy-wordpress-dizajn/">Доработка темы WordPress под дизайн сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/adaptaciya-wordpress-dlya-mobilnyh/">Адаптация сайта WordPress для мобильных устройств</a></li><li><a href="/uslugi/sozdanie-sajtov/uskorenie-wordpress/">Ускорение сайта WordPress и оптимизация загрузки</a></li><li><a href="/uslugi/sozdanie-sajtov/tehnicheskaya-seo-nastrojka/">Техническая SEO-настройка сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-yandex-metrika/">Настройка Яндекс Метрики: цели и события</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-yandex-direct/">Настройка Яндекс Директа для малого бизнеса</a></li><li><a href="/uslugi/sozdanie-sajtov/target-vk/">Таргетированная реклама ВКонтакте</a></li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a></li><li><a href="/uslugi/sozdanie-sajtov/seo-prodvizhenie-sajta/">SEO-продвижение сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/seo-audit-sajta/">SEO-аудит сайта</a></li></ul>', '<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайтов и лендингов на WordPress</a></li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a></li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a></li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a></li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка и настройка WordPress на хостинге</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и SSL-сертификата</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-bazy-dannyh-wordpress/">Настройка подключения WordPress к базе данных</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotki-i-lechenie-wordpress/">Доработка WordPress и исправление ошибок</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotka-temy-wordpress-dizajn/">Доработка темы WordPress под дизайн сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/adaptaciya-wordpress-dlya-mobilnyh/">Адаптация сайта WordPress для мобильных устройств</a></li><li><a href="/uslugi/sozdanie-sajtov/uskorenie-wordpress/">Ускорение сайта WordPress и оптимизация загрузка</a></li><li><a href="/uslugi/sozdanie-sajtov/tehnicheskaya-seo-nastrojka/">Техническая SEO-настройка сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-yandex-metrika/">Настройка Яндекс Метрики: цели и события</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-yandex-direct/">Настройка Яндекс Директа для малого бизнеса</a></li><li><a href="/uslugi/sozdanie-sajtov/target-vk/">Таргетированная реклама ВКонтакте</a></li><li><a href="/uslugi/sozdanie-sajtov/seo-prodvizhenie-sajta/">SEO-продвижение сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/seo-audit-sajta/">SEO-аудит сайта</a></li></ul>', 1, 'CATIDX FULL-UL'),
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

# --- bump dark-neon.css version after stylesheet update -------------------
_css_bumped = 0
for f in html_files:
    if not os.path.isfile(f):
        continue
    with open(f, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    if "dark-neon.css?v=20261219-3" not in s:
        continue
    s = s.replace("dark-neon.css?v=20261219-3", "dark-neon.css?v=20261219-4")
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(s)
    _css_bumped += 1
print("dark-neon.css version bumped on %d page(s)" % _css_bumped)

# --- sitemap_index.xml + rebuilt sitemap.xml -----------------------------
pairs = []
for name in SUB_SITEMAPS:
    if not os.path.exists(name):
        print("WARN: missing sub-sitemap %s" % name)
        continue
    with open(name, encoding="utf-8") as fh:
        txt = fh.read()
    for loc, lastmod in re.findall(
        r"<loc>([^<]+)</loc>(?:\s*<lastmod>([^<]*)</lastmod>)?", txt
    ):
        pairs.append((loc.strip(), (lastmod or "").strip()))

union = {}
for loc, lastmod in pairs:
    if loc in union:
        if lastmod > union[loc]:
            union[loc] = lastmod
    else:
        union[loc] = lastmod

# make sure portfolio is present in page-sitemap.xml
if os.path.exists("page-sitemap.xml") and "/portfolio/" not in open("page-sitemap.xml", encoding="utf-8").read():
    ps = open("page-sitemap.xml", encoding="utf-8").read()
    ps = ps.replace("</urlset>", "\t<url><loc>%s/portfolio/</loc><lastmod>2026-12-03T04:12:00+00:00</lastmod></url>\n</urlset>" % BASE)
    open("page-sitemap.xml", "w", encoding="utf-8").write(ps)
    union[BASE + "/portfolio/"] = "2026-12-03T04:12:00+00:00"
    print("Added /portfolio/ to page-sitemap.xml")

index_xml = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(
        "\t<sitemap><loc>%s/%s</loc></sitemap>\n" % (BASE, name) for name in SUB_SITEMAPS if os.path.exists(name)
    )
    + "</sitemapindex>\n"
)
open("sitemap_index.xml", "w", encoding="utf-8").write(index_xml)
print("sitemap_index.xml written")

def order_key(loc):
    return (loc != BASE + "/", loc)

sorted_locs = sorted(union.keys(), key=order_key)
url_xml = []
for loc in sorted_locs:
    lm = union.get(loc) or "2026-12-03T04:12:00+00:00"
    url_xml.append("\t<url>\n\t\t<loc>%s</loc>\n\t\t<lastmod>%s</lastmod>\n\t\t<changefreq>weekly</changefreq>\n\t</url>\n" % (loc, lm))
sitemap_xml = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(url_xml)
    + "</urlset>\n"
)
open("sitemap.xml", "w", encoding="utf-8").write(sitemap_xml)
print("sitemap.xml rewritten: %d urls" % len(sorted_locs))

# --- download missing assets ---------------------------------------------
for url, rel in DOWNLOADS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "mirror-fix/1.0 (+https://ipkorotkov.online)"})
        data = urllib.request.urlopen(req, timeout=60).read()
        os.makedirs(os.path.dirname(rel), exist_ok=True)
        with open(rel, "wb") as fh:
            fh.write(data)
        print("FETCHED %s (%d bytes)" % (rel, len(data)))
    except Exception as e:  # noqa: BLE001
        print("FETCH FAIL %s -> %s" % (url, e))

# --- regenerate missing WP image sizes (srcset variants) -----------------
try:
    from PIL import Image
except ImportError:
    Image = None
    for args in (["pillow"], ["--break-system-packages", "pillow"]):
        p = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + args,
                           capture_output=True, text=True)
        if p.returncode == 0:
            try:
                from PIL import Image
                break
            except ImportError:
                continue
        print("PIP FAIL %s: %s" % (" ".join(args),
                                    (p.stderr or p.stdout).strip().splitlines()[:2]))
    if Image is None:
        a = subprocess.run(["sudo", "apt-get", "install", "-y", "-qq", "python3-pil"],
                           capture_output=True, text=True)
        print("APT python3-pil rc=%s" % a.returncode)
        try:
            from PIL import Image
        except ImportError:
            pass
    if Image is None:
        print("NO IMAGE TOOLKIT: PIL unavailable, convert=%s" % shutil.which("convert"))

UP_RE = re.compile(
    r"https://ipkorotkov\.online/wp-content/uploads/[^\s\"'<>)]+\.(?:jpe?g|png|webp|gif)",
    re.I,
)
SIZE_RE = re.compile(r"^(.+)-(\d+)x(\d+)\.(\w{3,4})$")


def _gen_image(src_p, dst_p, w, h, crop=False):
    """Resize src to (w, h); Pillow first, ImageMagick fallback."""
    if Image is not None:
        try:
            img = Image.open(src_p)
            if dst_p.lower().endswith((".jpg", ".jpeg")):
                img = img.convert("RGB")
            if crop:
                sw, sh = img.size
                tr = w / h
                if sw / sh > tr:
                    nw = int(sh * tr)
                    left = (sw - nw) // 2
                    img = img.crop((left, 0, left + nw, sh))
                else:
                    nh = int(sw / tr)
                    top = (sh - nh) // 2
                    img = img.crop((0, top, sw, top + nh))
            img = img.resize((w, h), Image.LANCZOS)
            os.makedirs(os.path.dirname(dst_p), exist_ok=True)
            if dst_p.lower().endswith((".jpg", ".jpeg")):
                img.save(dst_p, "JPEG", quality=82, optimize=True)
            elif dst_p.lower().endswith(".png"):
                img.save(dst_p, "PNG", optimize=True)
            else:
                img.save(dst_p)
            return True
        except Exception as e:  # noqa: BLE001
            print("IMG PIL FAIL %s: %s" % (dst_p, e))
    magick = shutil.which("magick") or shutil.which("convert")
    if not magick:
        return False
    os.makedirs(os.path.dirname(dst_p), exist_ok=True)
    cmd = [magick, src_p]
    if crop:
        cmd += ["-resize", "%dx%d^" % (w, h), "-gravity", "center",
                "-extent", "%dx%d" % (w, h)]
    else:
        cmd += ["-resize", "%dx%d!" % (w, h)]
    if dst_p.lower().endswith((".jpg", ".jpeg")):
        cmd += ["-quality", "82"]
    cmd += [dst_p]
    try:
        subprocess.run(cmd, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as e:  # noqa: BLE001
        print("IMG IM FAIL %s: %s" % (dst_p, e))
        return False


up_urls = set()
for f in html_files:
    if not os.path.isfile(f):
        continue
    with open(f, encoding="utf-8", errors="replace") as fh:
        up_urls.update(UP_RE.findall(fh.read()))


def _img_area(pth):
    if Image is None:
        return 0
    try:
        with Image.open(pth) as im:
            return im.width * im.height
    except Exception:
        return 0


gen_images = skipped_images = 0
for u in sorted(up_urls):
    path = urllib.parse.unquote(u.split("ipkorotkov.online/")[1])
    if os.path.isfile(path):
        continue
    m = SIZE_RE.match(path)
    if not m:
        print("IMG NO SOURCE %s" % path)
        skipped_images += 1
        continue
    stem, w, h, ext = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    cands = []
    if os.path.isfile(stem + "." + ext):
        cands.append(stem + "." + ext)
    dirname = os.path.dirname(path)
    if os.path.isdir(dirname):
        prefix = os.path.basename(stem) + "-"
        for f2 in os.listdir(dirname):
            if f2.startswith(prefix) and f2.endswith("." + ext) and f2 != os.path.basename(path):
                m2 = SIZE_RE.match(f2)
                if m2 and (int(m2.group(2)), int(m2.group(3))) != (w, h):
                    cands.append(os.path.join(dirname, f2))
    if not cands:
        print("IMG NO SOURCE %s" % path)
        skipped_images += 1
        continue
    best = max(cands, key=_img_area)
    if _gen_image(best, path, w, h):
        gen_images += 1
    else:
        skipped_images += 1
print("Image sizes generated: %d (unresolved: %d)" % (gen_images, skipped_images))

# --- targeted rebuilds for originals whose source file is lost -----------
# (source path, destination path, width, height) — rebuild og:image files
# from the closest available version of the same image.
FALLBACK_REBUILDS = [
    ("wp-content/uploads/2026/11/browser_1217683-300x300.png",
     "wp-content/uploads/2026/11/browser_1217683.png", 512, 512),
    ("wp-content/uploads/2026/11/Разработка-сайтов-на-WordPress.jpg",
     "wp-content/uploads/2026/11/Иллюстрация-разработки-сайтов-и-WordPress.jpg", 1200, 675),
]
for src_p, dst_p, fw, fh_ in FALLBACK_REBUILDS:
    if os.path.isfile(dst_p) or not os.path.isfile(src_p):
        continue
    if _gen_image(src_p, dst_p, fw, fh_, crop=True):
        print("FALLBACK REBUILD %s" % dst_p)
    else:
        print("FALLBACK FAIL %s" % dst_p)

# --- publish covers and images from Yandex Disk ---------------------------
# main-repo/scripts/covers.json lists entries:
#   {"public_url": "https://yadi.sk/i/...", "target": "covers/cover.webp"}
# Each file is downloaded from the public Yandex Disk link (public API, no
# auth needed) and written into gh-pages; the commit step below picks it up.
# Adding a new image = upload it to the Disk, append one line to covers.json,
# run the "Fix static mirror (one-shot)" workflow. No manual GitHub UI work.
MANIFEST = os.path.join("main-repo", "scripts", "covers.json")
covers_done = covers_fail = 0
if os.path.isfile(MANIFEST):
    try:
        entries = json.load(open(MANIFEST, encoding="utf-8")).get("covers", [])
    except Exception as e:  # noqa: BLE001
        entries = []
        print("COVERS manifest parse fail: %s" % e)
    for entry in entries:
        url, rel = entry.get("public_url"), entry.get("target")
        if not url or not rel:
            print("COVERS bad entry: %r" % (entry,))
            continue
        try:
            api = (
                "https://cloud-api.yandex.net/v1/disk/public/resources/download"
                "?public_key=" + urllib.parse.quote(url, safe="")
            )
            req = urllib.request.Request(api, headers={"User-Agent": "mirror-fix/1.0 (+https://ipkorotkov.online)"})
            href = json.load(urllib.request.urlopen(req, timeout=60))["href"]
            req2 = urllib.request.Request(href, headers={"User-Agent": "mirror-fix/1.0 (+https://ipkorotkov.online)"})
            data = urllib.request.urlopen(req2, timeout=180).read()
            if len(data) < 100:
                raise ValueError("downloaded too small: %d bytes" % len(data))
            os.makedirs(os.path.dirname(rel) or ".", exist_ok=True)
            with open(rel, "wb") as fh:
                fh.write(data)
            covers_done += 1
            print("COVER FETCHED %s (%d bytes)" % (rel, len(data)))
        except Exception as e:  # noqa: BLE001
            covers_fail += 1
            print("COVER FETCH FAIL %s -> %s: %s" % (url, rel, e))
else:
    print("COVERS manifest not found: %s" % MANIFEST)
print("Covers published from Yandex Disk: %d (failed: %d)" % (covers_done, covers_fail))

# --- cleanup: keep main-repo checkout out of the pushed tree -------------
subprocess.run(["rm", "-rf", "main-repo"], check=False)
subprocess.run(["git", "rm", "-r", "--cached", "main-repo"], check=False,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("main-repo cleanup done")

# --- final asset audit ----------------------------------------------------
missing = set()
for f in html_files:
    if not os.path.isfile(f):
        continue
    with open(f, encoding="utf-8", errors="replace") as fh:
        s = fh.read()
    refs = re.findall(r'(?:src|href)=["\']([^"\']+)["\']', s)
    refs += RE_CSS_URL.findall(s)
    for u in refs:
        u = urllib.parse.unquote(u)
        if not u.startswith(BASE):
            continue
        path = u[len(BASE):].split("#")[0].split("?")[0]
        if not path or path.endswith("/") or path.endswith((".html", ".htm")):
            continue
        local = path.lstrip("/")
        if not (
            os.path.isfile(local)
            or os.path.isfile(os.path.join(local, "index.html"))
        ):
            missing.add(path)

print("=== REMAINING MISSING LOCAL ASSETS (%d) ===" % len(missing))
for p in sorted(missing):
    print("  %s" % p)
print("done.")
