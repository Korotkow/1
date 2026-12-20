# p2 restore part C (20.12): catalog full list is already in final state
# (built by earlier runs: top-6 + WP block + analytics + target-vk + SEO pages).
# This part only verifies the order and reports; no replacements needed.
import re
CATINDEX = 'uslugi/index.html'
try:
    _s = open(CATINDEX, encoding='utf-8', errors='replace').read()
    _uls = re.findall(r'<ul class="kc-svc-list">.*?</ul>', _s, re.S)
    _full = max(_uls, key=len)
    _slugs = re.findall(r'href="/uslugi/sozdanie-sajtov/([^/]+)/"', _full)
    _exp = ['sozdanie-sajtov-pod-klyuch', 'zakazat-sozdanie-sajta', 'sajt-na-bitriks', 'sajt-na-tilde',
            'internet-magazin-pod-klyuch', 'landing-na-zakaz', 'nastrojka-wordpress-na-hostinge',
            'nastrojka-domena-dns-ssl', 'nastrojka-bazy-dannyh-wordpress', 'dorabotki-i-lechenie-wordpress',
            'dorabotka-temy-wordpress-dizajn', 'adaptaciya-wordpress-dlya-mobilnyh', 'uskorenie-wordpress',
            'tehnicheskaya-seo-nastrojka', 'nastrojka-yandex-metrika', 'nastrojka-yandex-direct',
            'target-vk', 'seo-prodvizhenie-sajta', 'seo-audit-sajta']
    if _slugs == _exp:
        print('CATIDX FULL-UL: already applied (%d items)' % len(_slugs))
    else:
        print('CATIDX FULL-UL: order differs from expected (%d items)' % len(_slugs))
        print('live order: %r' % _slugs)
except Exception as _e:
    print('CATIDX FULL-UL FAIL: ' + repr(_e))
