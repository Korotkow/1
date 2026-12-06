# -*- coding: utf-8 -*-
"""Собирает 5 новых страниц услуг из шаблона, вставляет контактный блок
на все страницы услуг, обновляет каталог и post-sitemap.xml, затем собирает
новую статью блога (tools/blog-posts/build_blog.py).
Идемпотентный запуск: всё уже сделанное — SKIP, ничего не падает.
Запускается из checkout ветки gh-pages (ROOT = текущая рабочая директория)."""
import glob
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.getcwd()

from spec1 import SERVICES_A, NEW_DATE
from spec2 import SERVICES_B, CATALOG_INSERTS, SITEMAP_URLS
from spec3 import SERVICES_C, CATALOG_INSERTS_C, CATEGORY_PATCHES, SITEMAP_URLS_C, NEW_DATE_C
