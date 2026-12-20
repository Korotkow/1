# p2 restore part A (20.12): category + homepage patches, post-REN anchors
import os

def _rep_file(path, old, new, n, label):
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

CATPAGE = 'uslugi/sozdanie-sajtov/index.html'
CATINDEX = 'uslugi/index.html'
HOMEPAGE = 'index.html'

_PATCHES_A = [
    (CATPAGE, 'Создание сайтов — услуги веб-разработки | Коротков', 'Создание сайтов: WordPress, Bitrix, Tilda — услуги | Коротков', 3, 'CAT TITLE'),
    (CATPAGE, 'Создание сайтов и лендингов, настройка, доработка и исправление ошибок WordPress. Услуги веб-разработки с согласованием задач и результата.', 'Создание сайтов и лендингов: WordPress, Bitrix и Tilda. Настройка, доработка, SEO и реклама. Согласуем задачу и цену до старта.', 3, 'CAT DESC'),
    (CATPAGE, 'В этом разделе собраны работы с сайтами на WordPress: создание и настройка, исправление конкретных ошибок, адаптация интерфейса и базовая техническая подготовка. Доступность каждой задачи определяется по текущей теме, плагинам, хостингу и исходным материалам.', 'В этом разделе собраны работы с сайтами: создание и настройка на WordPress, Bitrix и Tilda, исправление конкретных ошибок, адаптация интерфейса и базовая техническая подготовка. Доступность каждой задачи определяется по текущей платформе, хостингу и исходным материалам.', 1, 'CAT INTRO'),
    (CATPAGE, 'Доработка и качество работы сайта', 'WordPress и доработка сайта', 1, 'CAT H3-2'),
    (CATPAGE, '<ul class="wp-block-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайта или лендинга на WordPress</a> — структура страниц, оформление и согласованные функции.</li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a> — одностраничный сайт под задачу: оффер, заявки, мобильная версия и Метрика.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка WordPress на хостинге</a> — первичная настройка и проверка запуска.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и HTTPS</a> — подключение домена к хостингу и проверка сертификата.</li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a> — от структуры страниц до технической настройки и запуска.</li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a> — каталог, карточки товаров, корзина и оформление заказов.</li></ul>', '<ul class="wp-block-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайта или лендинга на WordPress</a> — структура страниц, оформление и согласованные функции.</li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a> — от структуры страниц до технической настройки и запуска.</li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a> — одностраничный сайт под задачу: оффер, заявки, мобильная версия и Метрика.</li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a> — каталог, карточки товаров, корзина и оформление заказов.</li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a> — каталог, интеграция с 1С и корпоративный сайт на полноценной CMS.</li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a> — быстрый запуск лендинга или визитки на конструкторе.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка WordPress на хостинге</a> — первичная настройка и проверка запуска.</li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и HTTPS</a> — подключение домена к хостингу и проверка сертификата.</li></ul>', 1, 'CAT UL1'),
    (HOMEPAGE, '<h3>Сайты и WordPress</h3>', '<h3>Сайты</h3>', 1, 'HOME H3'),
    (HOMEPAGE, 'Сайты на WordPress, Python-скрипты, сбор и обработка данных, VPS и серверы, 3D-моделирование деталей.', 'Сайты на WordPress, Bitrix и Tilda, Python-скрипты, сбор и обработка данных, VPS и серверы, 3D-моделирование деталей.', 1, 'HOME LEAD'),
]
for _path, _old, _new, _n, _label in _PATCHES_A:
    try:
        _rep_file(_path, _old, _new, _n, _label)
    except Exception as _e:
        print(_label + ' FAIL: ' + repr(_e))
