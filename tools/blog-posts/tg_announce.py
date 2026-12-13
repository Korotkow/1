#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Telegram-анонсы статей ipkorotkov.online в канал @ipkorotkovonline.

Публикация через бота @ipkorotkov_publisher_bot: токен берётся из секрета
репозитория (env TG_BOT_TOKEN), в код не вшивается и в логи не печатается.

Режимы (argv):
  test [slug]    — проверка токена и доступа к чату + одна [ТЕСТ]-публикация
                   (состояние не обновляется; тестовый пост удалить руками в канале)
  publish [slug] — публикация всех статей, которых нет в tg_state.json
                   (или одной по слагу), затем обновление tg_state.json

Анонс: og_title + og_desc + ссылка на статью (обычный текст, без parse_mode —
Telegram сам делает ссылку кликабельной). Обложка: blog/<slug>/cover.webp с
сайта; если Telegram не принял формат по URL — скачиваем, конвертируем в JPEG
и отправляем файлом.

Состояние: tools/blog-posts/tg_state.json — список уже опубликованных slug.
Идемпотентность: повторный запуск без новых статей ничего не шлёт.
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from articles import ARTICLES

BASE = 'https://ipkorotkov.online'
CHANNEL = '@ipkorotkovonline'
STATE_PATH = os.path.join(HERE, 'tg_state.json')
TMP = os.environ.get('RUNNER_TEMP', '/tmp')

TOKEN = os.environ.get('TG_BOT_TOKEN', '')
API = 'https://api.telegram.org/bot' + TOKEN + '/'


def api_call(method, **fields):
    data = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(
        API + method, data=data,
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode('utf-8', 'replace')[:300]
        except Exception:
            body = str(e)
        return {'ok': False, 'error_code': e.code, 'description': body}
    except Exception as e:  # noqa: BLE001
        return {'ok': False, 'error_code': 'network', 'description': str(e)[:300]}


def make_caption(a, test=False):
    url = BASE + '/blog/' + a['slug'] + '/'
    cap = a['og_title'] + '\n\n' + a['og_desc'] + '\n\nПодробнее: ' + url
    if test:
        cap = '[ТЕСТ-публикация] ' + cap
    if len(cap) > 1000:  # лимит подписи sendPhoto — 1024 символа
        cap = cap[:997] + '... '
        cap += url
    return cap


def _cover_to_jpg(cover_url):
    """Скачивает обложку и сохраняет JPEG рядом (для отправки файлом)."""
    req = urllib.request.Request(cover_url, headers={'User-Agent': 'Mozilla/5.0'})
    raw = urllib.request.urlopen(req, timeout=30).read()
    try:
        from PIL import Image
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', 'pillow'],
                       check=False, capture_output=True)
        from PIL import Image
    import io
    img = Image.open(io.BytesIO(raw)).convert('RGB')
    jpg = os.path.join(TMP, 'tg_cover.jpg')
    img.save(jpg, 'JPEG', quality=88)
    return jpg


def send_photo(cover_url, caption):
    res = api_call('sendPhoto', chat_id=CHANNEL, photo=cover_url, caption=caption)
    if res.get('ok'):
        return res
    desc = str(res.get('description', ''))
    if res.get('error_code') == 400 or 'photo' in desc.lower():
        try:
            jpg = _cover_to_jpg(cover_url)
        except Exception as e:  # noqa: BLE001
            return {'ok': False, 'error_code': 'cover', 'description': str(e)[:300]}
        p = subprocess.run(
            ['curl', '-sS', '-X', 'POST', API + 'sendPhoto',
             '-F', 'chat_id=' + CHANNEL,
             '-F', 'photo=@' + jpg,
             '-F', 'caption=' + caption],
            capture_output=True, text=True, timeout=60)
        try:
            return json.loads(p.stdout)
        except Exception:  # noqa: BLE001
            return {'ok': False, 'error_code': 'curl',
                    'description': (p.stdout or p.stderr)[:300]}
    return res


def load_state():
    if os.path.isfile(STATE_PATH):
        with open(STATE_PATH, encoding='utf-8') as f:
            return json.load(f)
    return {'published': []}


def main():
    if not TOKEN:
        print('FAIL: TG_BOT_TOKEN не задан (секрет репозитория)')
        return 1
    mode = sys.argv[1] if len(sys.argv) > 1 else 'test'
    slug_filter = sys.argv[2].strip() if len(sys.argv) > 2 else ''
    if mode not in ('test', 'publish'):
        print('FAIL: режим должен быть test или publish, получено: %r' % mode)
        return 1

    me = api_call('getMe')
    if not me.get('ok'):
        print('FAIL getMe:', me)
        return 1
    print('OK getMe: @' + str(me['result'].get('username')))
    chat = api_call('getChat', chat_id=CHANNEL)
    if not chat.get('ok'):
        print('FAIL getChat %s:' % CHANNEL, chat)
        return 1
    print('OK getChat:', chat['result'].get('title', CHANNEL))

    state = load_state()
    published = state.setdefault('published', [])

    candidates = [a for a in ARTICLES if a['slug'] not in published]
    if slug_filter:
        candidates = [a for a in ARTICLES if a['slug'] == slug_filter]
    if not candidates:
        print('SKIP: новых статей нет (в state %d)' % len(published))
        if mode == 'test':
            candidates = [ARTICLES[-1]]  # тест — на последней статье из манифеста
        else:
            return 0

    sent = []
    for a in candidates:
        cover = BASE + '/blog/' + a['slug'] + '/cover.webp'
        res = send_photo(cover, make_caption(a, test=(mode == 'test')))
        if res.get('ok'):
            msg = res.get('result', {})
            print('OK publish:', a['slug'], '| message_id:', msg.get('message_id'))
            sent.append(a['slug'])
        else:
            print('FAIL publish:', a['slug'], res)
            return 1
        if mode == 'test':
            break  # тест — ровно одна публикация

    if mode == 'publish':
        published.extend(sent)
        with open(STATE_PATH, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
            f.write('\n')
        print('STATE: published =', published)

    print('DONE mode=%s sent=%d' % (mode, len(sent)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
