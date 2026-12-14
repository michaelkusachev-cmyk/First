#!/usr/bin/env python3
"""Скачивает фотоотчёты с публичной ссылки Яндекс.Диска и готовит их для сайта.

python3 fetch_yadisk.py <public_url> <out_dir>

Каждая папка верхнего уровня = один отчёт -> <out_dir>/<slug>/NNN.jpg (1600 px)
и <out_dir>/<slug>/t/NNN.jpg (480 px). Список — <out_dir>/manifest.json.
"""
import io, json, re, sys, time, urllib.parse, urllib.request
from PIL import Image, ImageOps

API = 'https://cloud-api.yandex.net/v1/disk/public/resources'
TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
              'a b v g d e e zh z i y k l m n o p r s t u f h ts ch sh sch - y - e yu ya'.split()))


def slug(s):
    s = ''.join(TR.get(c, c) for c in s.lower()).replace('-', '')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-') or 'otchet'


def get(url, tries=4):
    for a in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return r.read()
        except Exception as e:
            if a == tries - 1:
                raise
            time.sleep(3 * (a + 1))


def listing(key, path=''):
    items, off = [], 0
    while True:
        q = {'public_key': key, 'limit': 200, 'offset': off, 'sort': 'name'}
        if path:
            q['path'] = path
        d = json.loads(get(API + '?' + urllib.parse.urlencode(q)))
        emb = d.get('_embedded')
        if emb is None:  # ссылка на один файл
            return d, [d]
        items += emb['items']
        off += len(emb['items'])
        if off >= emb['total'] or not emb['items']:
            return d, items


def walk(key, path=''):
    _, items = listing(key, path)
    for it in items:
        if it['type'] == 'dir':
            yield from walk(key, it['path'])
        elif (it.get('media_type') == 'image' or re.search(r'\.(jpe?g|png|heic|webp)$', it['name'], re.I)):
            yield it


def save(raw, dst, size, q):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
    im.thumbnail((size, size), Image.LANCZOS)
    im.save(dst, quality=q, optimize=True, progressive=True)
    return im.size


def main(url, out):
    import pathlib
    out = pathlib.Path(out)
    root, top = listing(url)
    groups = {}
    for it in top:
        if it['type'] == 'dir':
            groups[it['name']] = list(walk(url, it['path']))
    loose = [it for it in top if it['type'] == 'file']
    if loose:
        groups.setdefault(root.get('name') or 'otchet', []).extend(loose)
    manifest = []
    for name, files in groups.items():
        files.sort(key=lambda f: f['name'])
        s = slug(name)
        (out / s / 't').mkdir(parents=True, exist_ok=True)
        photos = []
        for i, f in enumerate(files, 1):
            raw = get(f['file'])
            fn = f'{i:03d}.jpg'
            w, h = save(raw, out / s / fn, 1600, 80)
            save(raw, out / s / 't' / fn, 480, 72)
            photos.append({'f': fn, 'w': w, 'h': h})
            print(name, i, '/', len(files), flush=True)
        manifest.append({'name': name, 'slug': s, 'photos': photos})
    (out / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:3])
