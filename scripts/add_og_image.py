#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Add the shared analytics Open Graph cover to the analytics and parsing service pages.

Runs from the gh-pages checkout root, after build_services.py has generated
those pages. Idempotent: existing og:image tags are left unchanged.
"""
import os
import re
import sys

ROOT = os.getcwd()
USLUGI_DIR = os.path.join(ROOT, "uslugi")

TARGETS = {
    "nastrojka-yandex-metrika": "sozdanie-sajtov",
    "nastrojka-yandex-direct": "sozdanie-sajtov",
    "vygruzka-1c-excel": "1s-avtomatizaciya-ucheta",
    "ii-avtomatizaciya-dokumenty": "programmirovanie-avtomatizaciya",
    "kartochki-tovarov-marketplejsov": "programmirovanie-avtomatizaciya",
    "parser-cen": "parsing-obrabotka-dannyh",
    "razrabotka-parsera-saytov": "parsing-obrabotka-dannyh",
    "avtomatizaciya-excel-csv": "parsing-obrabotka-dannyh",
    "konvertaciya-csv-xml-json-python": "parsing-obrabotka-dannyh",
    "zakazat-sozdanie-sajta": "sozdanie-sajtov",
    "seo-prodvizhenie-sajta": "sozdanie-sajtov",
    "programma-na-zakaz": "programmirovanie-avtomatizaciya",
    "skripty-na-zakaz": "programmirovanie-avtomatizaciya",
    "landing-na-zakaz": "sozdanie-sajtov",
    "vnedrenie-ii-v-biznes": "programmirovanie-avtomatizaciya",
    "nastrojka-1s-udalenno": "1s-avtomatizaciya-ucheta",
    "soprovozhdenie-1s": "1s-avtomatizaciya-ucheta",
    "seo-audit-sajta": "sozdanie-sajtov",
    "chat-bot-dlya-biznesa": "programmirovanie-avtomatizaciya",
}

OG_IMAGE_URL = "https://ipkorotkov.online/covers/cover-analytics.webp"
OG_IMAGE_TAG = f'<meta property="og:image" content="{OG_IMAGE_URL}">'
OG_URL_RE = re.compile(
    r'''<meta\s+property=["']og:url["']\s+content=["'][^"']+["']\s*/?>''',
    re.IGNORECASE,
)
OG_IMAGE_RE = re.compile(r'''<meta\s+property=["']og:image["']''', re.IGNORECASE)


def process_file(path):
    with open(path, "r", encoding="utf-8") as fh:
        content = fh.read()

    if OG_IMAGE_RE.search(content):
        return "skipped_exists"

    match = OG_URL_RE.search(content)
    if not match:
        print(f"ERROR: og:url anchor missing: {path}", file=sys.stderr)
        return "error"

    pos = match.end()
    content = content[:pos] + "\n    " + OG_IMAGE_TAG + content[pos:]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    return "inserted"


def main():
    if not os.path.isdir(USLUGI_DIR):
        print(f"FATAL: services directory not found: {USLUGI_DIR}", file=sys.stderr)
        return 1

    results = {}
    for slug, category in TARGETS.items():
        path = os.path.join(USLUGI_DIR, category, slug, "index.html")
        if not os.path.isfile(path):
            print(f"ERROR: target page missing: {path}", file=sys.stderr)
            results[slug] = "missing"
            continue
        try:
            results[slug] = process_file(path)
        except Exception as exc:
            print(f"ERROR processing {path}: {exc}", file=sys.stderr)
            results[slug] = "error"

    for status in ("inserted", "skipped_exists", "missing", "error"):
        count = sum(value == status for value in results.values())
        print(f"{status}: {count}")

    if len(results) != len(TARGETS) or any(
        value in ("missing", "error") for value in results.values()
    ):
        print(f"FATAL: expected all {len(TARGETS)} target pages", file=sys.stderr)
        return 1

    print(f"OK: og:image is present on all {len(TARGETS)} target pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
