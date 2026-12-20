# p2 restore part B (20.12): catalog index — kicker, desc, top list
CATINDEX = 'uslugi/index.html'

_PATCHES_B = [
    (CATINDEX, '01 · САЙТЫ И WORDPRESS', '01 · САЙТЫ', 1, 'CATIDX KICKER'),
    (CATINDEX, 'Разработка сайтов и лендингов, установка и настройка WordPress, исправление ошибок, доработка темы, адаптация мобильной версии и базовая техническая подготовка.', 'Разработка сайтов и лендингов на WordPress, Bitrix и Tilda, исправление ошибок, доработка темы, адаптация мобильной версии и базовая техническая подготовка.', 1, 'CATIDX DESC'),
    (CATINDEX, '<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайтов и лендингов на WordPress</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-wordpress-na-hostinge/">Установка и настройка WordPress на хостинге</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-domena-dns-ssl/">Настройка домена, DNS и SSL-сертификата</a></li><li><a href="/uslugi/sozdanie-sajtov/nastrojka-bazy-dannyh-wordpress/">Настройка подключения WordPress к базе данных</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotki-i-lechenie-wordpress/">Доработка WordPress и исправление ошибок</a></li><li><a href="/uslugi/sozdanie-sajtov/dorabotka-temy-wordpress-dizajn/">Доработка темы WordPress под дизайн сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/adaptaciya-wordpress-dlya-mobilnyh/">Адаптация сайта WordPress для мобильных устройств</a></li><li><a href="/uslugi/sozdanie-sajtov/uskorenie-wordpress/">Ускорение сайта WordPress и оптимизация загрузки</a></li><li><a href="/uslugi/sozdanie-sajtov/tehnicheskaya-seo-nastrojka/">Техническая SEO-настройка сайта</a></li></ul>', '<ul class="kc-svc-list"><li><a href="/uslugi/sozdanie-sajtov/sozdanie-sajtov-pod-klyuch/">Создание сайтов и лендингов на WordPress</a></li><li><a href="/uslugi/sozdanie-sajtov/zakazat-sozdanie-sajta/">Заказать создание сайта</a></li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-bitriks/">Сайт на 1С-Битрикс</a></li><li><a href="/uslugi/sozdanie-sajtov/sajt-na-tilde/">Сайт на Тильде</a></li><li><a href="/uslugi/sozdanie-sajtov/internet-magazin-pod-klyuch/">Интернет-магазин под ключ</a></li><li><a href="/uslugi/sozdanie-sajtov/landing-na-zakaz/">Лендинг на заказ</a></li></ul>', 1, 'CATIDX TOP-UL'),
]
for _path, _old, _new, _n, _label in _PATCHES_B:
    try:
        _rep_file(_path, _old, _new, _n, _label)
    except Exception as _e:
        print(_label + ' FAIL: ' + repr(_e))
