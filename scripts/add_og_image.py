# -*- coding: utf-8 -*-
# Проставляет og:image на SEO-страницы услуг (реюз существующих обложек).
# Запускается fix_mirror.py внутри воркфлоу fix-mirror.yml (repo Korotkow/1).

TARGETS = {
    "nastrojka-1s-udalenno": "1s-avtomatizaciya-ucheta",
    "izmenenie-dannyh-1s-bazah": "1s-avtomatizaciya-ucheta",
    "integraciya-1s-s-sajtom": "1s-avtomatizaciya-ucheta",
    "obnovlenie-konfiguracii-1c": "1s-avtomatizaciya-ucheta",
    "vnedrenie-1c-buhgalterii": "1s-avtomatizaciya-ucheta",
    "vnedrenie-1c-tpv": "1s-avtomatizaciya-ucheta",
    "soprovozhdenie-1s": "1s-avtomatizaciya-ucheta",
    "seo-prodvizhenie-sajta": "sozdanie-sajtov",
    "seo-audit-sajta": "sozdanie-sajtov",
    "chat-bot-dlya-biznesa": "programmirovanie-avtomatizaciya",
}

covers = {
    "1s-avtomatizaciya-ucheta": "covers/cover-analytics.webp",
    "sozdanie-sajtov": "covers/cover-analytics.webp",
    "programmirovanie-avtomatizaciya": "covers/cover-analytics.webp",
}
