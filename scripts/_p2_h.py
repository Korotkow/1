# --- p2 part H: FormSubmit alias endpoint for the contact form (27.12) ---
# Replaces the bare email in the form action and the AJAX fetch URL with the
# FormSubmit alias string (anti-scraping, activation letter 27.12.2026), and
# re-injects the v36 AJAX handler (restored from 6a9bfb97) on any page with
# contact-form-modern that has no handler yet. Idempotent.
import os

FORM_AJAX_JS = (
    '<script data-cfajax="v36">\n'
    '(function(){function init(){var f=document.querySelector(\'form.contact-form-modern\');if(!f||f.getAttribute(\'data-ajax-on\'))return;f.setAttribute(\'data-ajax-on\',\'1\');f.addEventListener(\'submit\',function(e){if(f.getAttribute(\'data-native\'))return;e.preventDefault();var btn=f.querySelector(\'.cf-submit\');var txt=btn?btn.innerHTML:\'\';if(btn){btn.disabled=true;btn.innerHTML=\'Отправляем…\';}var fl=f.querySelector(\'input[type=file]\');if(fl&&fl.files&&fl.files.length>0){f.setAttribute(\'data-native\',\'1\');f.submit();return;}var payload={};var fd=new FormData(f);fd.forEach(function(v,k){if(typeof v===\'string\')payload[k]=v;});var hint=null;var hTimer=setTimeout(function(){hint=document.createElement(\'div\');hint.className=\'cf-slow\';hint.style.cssText=\'margin-top:14px;color:#53677b;font-size:13px;line-height:1.5\';hint.innerHTML=\'Заявка всё ещё отправляется… если ждать не хочется, продублируйте в <a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Telegram</a>.\';f.appendChild(hint);},8000);var ctl=(\'AbortController\' in window)?new AbortController():null;var timer=ctl?setTimeout(function(){ctl.abort();},45000):null;fetch(\'https://formsubmit.co/ajax/e40a0c05221534a550bbc5519502d109\',{method:\'POST\',headers:{\'Content-Type\':\'application/json\',\'Accept\':\'application/json\'},body:JSON.stringify(payload)}).then(function(r){try{return r.json();}catch(err){return {};}}).then(function(d){if(timer)clearTimeout(timer);if(hTimer)clearTimeout(hTimer);if(hint&&hint.parentNode)hint.parentNode.removeChild(hint);var ok=d&&(d.success===\'true\'||d.success===true);if(ok){while(f.firstChild)f.removeChild(f.firstChild);var box=document.createElement(\'div\');box.className=\'cf-ok\';box.innerHTML=\'<h3>Заявка получена</h3><p>Спасибо! Мы свяжемся с вами по указанным контактам.</p>\';f.appendChild(box);}else{if(btn){btn.disabled=false;btn.innerHTML=txt;}var warn=document.createElement(\'div\');warn.className=\'cf-err\';warn.style.cssText=\'margin-top:14px;color:#8a3324;font-size:14px;line-height:1.5\';warn.innerHTML=\'Не удалось подтвердить отправку. Продублируйте заявку в <a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Telegram</a> или на почту tochka_rosta24@list.ru.\';f.appendChild(warn);}}).catch(function(){if(timer)clearTimeout(timer);if(hTimer)clearTimeout(hTimer);if(hint&&hint.parentNode)hint.parentNode.removeChild(hint);if(btn){btn.disabled=false;btn.innerHTML=txt;}var warn=document.createElement(\'div\');warn.className=\'cf-err\';warn.style.cssText=\'margin-top:14px;color:#8a3324;font-size:14px;line-height:1.5\';warn.innerHTML=\'Похоже, сервис отправки не ответил. Продублируйте заявку в <a href="https://t.me/+79641519362" target="_blank" rel="noopener noreferrer">Telegram</a> или на почту tochka_rosta24@list.ru.\';f.appendChild(warn);});});}if(document.readyState===\'loading\'){document.addEventListener(\'DOMContentLoaded\',init);}else{init();}})();\n'
    '</script>'
)

ALIAS = "e40a0c05221534a550bbc5519502d109"
ACTION_EMAIL = 'action="https://formsubmit.co/tochka_rosta24@list.ru"'
ACTION_ALIAS = 'action="https://formsubmit.co/' + ALIAS + '"'
AJAX_EMAIL = 'https://formsubmit.co/ajax/tochka_rosta24@list.ru'
AJAX_ALIAS = 'https://formsubmit.co/ajax/' + ALIAS

_p2h_action = _p2h_ajax = _p2h_injected = 0
for _p2h_f in html_files:
    if not os.path.isfile(_p2h_f):
        continue
    with open(_p2h_f, encoding="utf-8", errors="replace") as _p2h_fh:
        _p2h_s = _p2h_fh.read()
    _p2h_orig = _p2h_s
    if ACTION_EMAIL in _p2h_s:
        _p2h_s = _p2h_s.replace(ACTION_EMAIL, ACTION_ALIAS)
        _p2h_action += 1
    if AJAX_EMAIL in _p2h_s:
        _p2h_s = _p2h_s.replace(AJAX_EMAIL, AJAX_ALIAS)
        _p2h_ajax += 1
    if "contact-form-modern" in _p2h_s and 'data-cfajax="v36"' not in _p2h_s:
        _p2h_j = _p2h_s.rfind("</body>")
        if _p2h_j != -1:
            _p2h_s = _p2h_s[:_p2h_j] + FORM_AJAX_JS + "\n" + _p2h_s[_p2h_j:]
            _p2h_injected += 1
    if _p2h_s != _p2h_orig:
        with open(_p2h_f, "w", encoding="utf-8") as _p2h_fh:
            _p2h_fh.write(_p2h_s)
print("P2-H alias: action %d, ajax %d, injected %d" % (_p2h_action, _p2h_ajax, _p2h_injected))
