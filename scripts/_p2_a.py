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
