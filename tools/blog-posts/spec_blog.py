# -*- coding: utf-8 -*-
"""Мета статьи 'Автоматизация малого бизнеса в 2026'. Body — соседний файл body.html."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

SLUG = 'avtomatizaciya-malogo-biznesa-2026'
URL = 'https://ipkorotkov.online/blog/avtomatizaciya-malogo-biznesa-2026/'

OG_TITLE = 'Автоматизация малого бизнеса в 2026: пять задач, которые стоит отдать скриптам'
TITLE = OG_TITLE + ' | Коротков'
META_DESC = ('Что реально автоматизировать малому бизнесу в 2026: выгрузка из 1С в Excel, '
             'документы с нейросетями, цели в Яндекс Метрике, настройка Директа, карточки '
             'маркетплейсов. Без накруток и обещаний топов.')
OG_DESC = ('Выгрузка из 1С в Excel, документы с нейросетями, цели в Метрике, Директ и карточки '
           'маркетплейсов: что стоит автоматизировать и как это работает на практике.')
IMG_ALT = 'Автоматизация малого бизнеса: таблица, граф нейросети и шестерёнки'

DATE_PUB_ISO = '2026-12-06T04:00:00+03:00'
DATE_MOD_ISO = '2026-12-06T01:00:00+00:00'
DATE_PUB_RSS = 'Sun, 06 Dec 2026 04:00:00 +0300'
DATE_MOD_RSS = 'Sun, 06 Dec 2026 01:00:00 +0300'

BLOG_CAT_HREF = 'https://ipkorotkov.online/uslugi/'
BLOG_CAT_TEXT = 'Все услуги'


def get_body():
    with open(os.path.join(HERE, 'body.html'), encoding='utf-8') as f:
        return f.read()
