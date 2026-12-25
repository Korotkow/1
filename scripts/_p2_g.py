# p2 part G (25.12): клиенту нужно скачать RuDesktop для удалённой сессии —
# ссылки на официальный сайт загрузки на страницах удалённой помощи
# (услуга RuDesktop, услуга антивируса, категория kompyuternaya-pomoshch).
# Каждый патч: (tag, page, old, new, idem_fragment).
# Idempotent: idem_fragment присутствует на странице -> skip (второй прогон = no-op).
import os as _g_os

_MARK = 'rudesktop.ru/downloads'
_DL = '<a href="https://rudesktop.ru/downloads/">rudesktop.ru/downloads</a>'

_RU = 'uslugi/kompyuternaya-pomoshch/udalyonnoe-podklyuchenie-rudesktop/index.html'
_AV = 'uslugi/kompyuternaya-pomoshch/ustanovka-antivirusa-chistka-ot-virusov/index.html'
_CAT = 'uslugi/kompyuternaya-pomoshch/index.html'

_G_PATCHES = [
    ("RUDL-RU-LEAD", _RU,
     "шире, чем кажется.</p>",
     "шире, чем кажется.</p>\n"
     "<p><strong>Что нужно клиенту: программа для удалённого доступа.</strong> "
     "Работа идёт через RuDesktop — программу нужно установить на ваш компьютер заранее. "
     "Скачать бесплатно можно с официального сайта: " + _DL + " — установка занимает пару минут, "
     "есть версии для Windows, Linux, macOS и Android; бесплатной домашней версии (до 2 часов "
     "подключений в сутки) для разовой сессии достаточно. После установки сообщите ID и "
     "одноразовый пароль — они меняются при каждом запуске и действуют только для текущей сессии.</p>",
     "Что нужно клиенту: программа для удалённого доступа"),
    ("RUDL-RU-STEP", _RU,
     "Установка RuDesktop.</strong> Бесплатная программа ставится за пару минут; если она уже установлена — сразу переходим к следующему шагу.",
     "Установка RuDesktop.</strong> Бесплатная программа ставится за пару минут — " + _DL + " (официальный сайт); если она уже установлена — сразу переходим к следующему шагу.",
     "rudesktop.ru/downloads</a> (официальный сайт)"),
    ("RUDL-RU-NEED", _RU,
     "возможность установить RuDesktop или подтверждение, что он уже стоит;",
     "возможность установить RuDesktop (скачать бесплатно: " + _DL + ") или подтверждение, что он уже стоит;",
     "возможность установить RuDesktop (скачать бесплатно: <a"),
    ("RUDL-AV-STEP", _AV,
     "Подключение через RuDesktop.</strong> Устанавливается бесплатная программа, доступ по одноразовому паролю — все действия в прямом эфире.",
     "Подключение через RuDesktop.</strong> Устанавливается бесплатная программа (" + _DL + ", официальный сайт), доступ по одноразовому паролю — все действия в прямом эфире.",
     "rudesktop.ru/downloads</a>, официальный сайт)"),
    ("RUDL-AV-NEED", _AV,
     "возможность установить RuDesktop для удалённой сессии;",
     "возможность установить RuDesktop для удалённой сессии (скачать бесплатно: " + _DL + ");",
     "возможность установить RuDesktop для удалённой сессии (скачать бесплатно: <a"),
    ("RUDL-CAT", _CAT,
     "Для удалённой работы устанавливается RuDesktop: подключение по одноразовому паролю, все действия в прямом эфире, доступ закрывается сразу после сессии.",
     "Для удалённой работы устанавливается RuDesktop: подключение по одноразовому паролю, все действия в прямом эфире, доступ закрывается сразу после сессии. Программу клиенту нужно скачать заранее с официального сайта — " + _DL + "; бесплатной домашней версии (до 2 часов подключений в сутки) для разовой сессии достаточно.",
     "Программу клиенту нужно скачать заранее с официального сайта"),
]

_g_ins = _g_skip = _g_miss = 0
for _tag, _pg, _old, _new, _idem in _G_PATCHES:
    if not _g_os.path.isfile(_pg):
        print(_tag + " PATCH: page missing:", _pg)
        _g_miss += 1
        continue
    _s = open(_pg, encoding="utf-8").read()
    if _idem in _s:
        print(_tag + " PATCH: already present, skip")
        _g_skip += 1
        continue
    _c = _s.count(_old)
    if _c != 1:
        print(_tag + " PATCH: anchor count %d != 1 - SKIP" % _c)
        _g_skip += 1
        continue
    open(_pg, "w", encoding="utf-8").write(_s.replace(_old, _new))
    print(_tag + " PATCH: applied")
    _g_ins += 1
print("RUDESKTOP DL PATCHES: inserted %d (skip %d, missing %d)" % (_g_ins, _g_skip, _g_miss))
