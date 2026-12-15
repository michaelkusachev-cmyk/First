#!/usr/bin/env python3
"""Турнирные таблицы из Лунды -> edits.json для new_build.py.

python3 lunda_table.py <build.js> <lt_am.json> <lt_ma.json> <lt_pro.json> <out_edits.json>

lt_*.json — строки таблицы Лунды (страница «Сетка → Распределение»):
[["Фамилия Имя / Фамилия Имя", "В-Н-П", "Сеты", Очки, "Геймы"], ...] в порядке мест.
Пары сопоставляются с составами q по фамилиям; на сайте подпись пары — как в составе.
"""
import json, re, sys

ALIAS = {'kilchik': 'кильчик', 'kravtsova': 'кравцова', 'ageev': 'агеев', 'talapin': 'талапин',
         'shabalin': 'шабалин', 'yashkov': 'яшков', 'borodin': 'бородин', 'simonov': 'симонов',
         'mareev': 'мареев', 'kiselev': 'киселев'}


def norm(w):
    w = w.lower().replace('ё', 'е')
    return ALIAS.get(w, w)


def lunda_names(s):
    # «Фамилия Имя / Фамилия Имя» -> множество фамилий (первое слово каждой половины)
    return {norm(p.split()[0]) for p in s.split('/') if p.split()}


def site_names(p):
    return {norm(x.split()[-1]) for x in (p.get('a'), p.get('b')) if x}


def parse_q(js, div):
    m = re.search(r'(?:[{,])' + re.escape(div) + r':\[(.*?)\]', js[js.index('q={'):])
    pairs = []
    for a, b in re.findall(r'\{a:`([^`]*)`(?:,b:`([^`]*)`)?\}', m.group(1)):
        pairs.append({'a': a, 'b': b or None})
    return pairs


def main(build, f_am, f_ma, f_pro, out):
    js = open(build, encoding='utf-8').read()
    LT = {}
    for div, fn in (('am', f_am), ('ma', f_ma), ('pro', f_pro)):
        q = parse_q(js, div)
        rows = []
        used = set()
        for name, wdl, sets, pts, games in json.load(open(fn, encoding='utf-8')):
            ln = lunda_names(name)
            cand = [i for i, p in enumerate(q) if site_names(p) & ln and i not in used]
            if len(cand) != 1:
                raise SystemExit(f'{div}: не сопоставить «{name}» -> {[q[i] for i in cand]}')
            i = cand[0]; used.add(i); p = q[i]
            w, d, l = map(int, wdl.split('-'))
            sf, sa = map(int, sets.split(':')); gf, ga = map(int, games.split(':'))
            label = f"{p['a']} / {p['b']}" if p['b'] else p['a']
            rows.append({'pair': label, 'p': w + d + l, 'w': w, 'd': d, 'l': l, 'sf': sf, 'sa': sa, 'gf': gf, 'ga': ga, 'pts': pts})
        missing = [q[i] for i in range(len(q)) if i not in used]
        if missing:
            print(div, 'нет в Лунде:', missing)
        LT[div] = rows
    lt = 'var LT=' + json.dumps(LT, ensure_ascii=False, separators=(',', ':')) + ';'
    edits = []
    old = re.search(r'var LT=\{.*?\};function wt\(e\)\{return LT\[e\]\?\?', js)
    if old:
        edits.append([old.group(0), lt + 'function wt(e){return LT[e]??'])
    else:
        edits.append(['function wt(e){return Tt(', lt + 'function wt(e){return LT[e]??Tt('])
    json.dump(edits, open(out, 'w'), ensure_ascii=False)
    for d, r in LT.items():
        print(d, len(r), r[0]['pair'], r[0]['pts'])


if __name__ == '__main__':
    main(*sys.argv[1:6])
