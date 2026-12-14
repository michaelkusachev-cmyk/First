#!/usr/bin/env python3
"""Страница фотоотчёта: padel-sibhl/otchety/<slug>.html из padel-sibhl/img/otchety/manifest.json.

python3 make_otchet.py <slug> "<Заголовок>" "<12 декабря 2026>" ["<ссылка на альбом фотографа>"] ["<подпись: фото …>"]
"""
import html, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2] / 'padel-sibhl'

TPL = '''<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title} — фотоотчёт · Лига РЕ:КОРТС</title>
<meta name="description" content="{title}. {date}. {n} фото. Зимний Кубок Лиги РЕ:КОРТС, падел, Новосибирск.">
<meta property="og:title" content="{title} — фотоотчёт">
<meta property="og:image" content="https://sibhl.ru/padel/img/otchety/{slug}/{cover}">
<link rel="icon" type="image/svg+xml" href="/padel/favicon.svg">
<style>
@font-face{{font-family:M;font-weight:100 900;font-display:swap;src:url(/padel/assets/montserrat-cyrillic-wght-normal-EAA9jha_.woff2) format("woff2-variations");unicode-range:U+400-45F,U+490-491,U+2116}}
@font-face{{font-family:M;font-weight:100 900;font-display:swap;src:url(/padel/assets/montserrat-latin-wght-normal-l_AIctKy.woff2) format("woff2-variations");unicode-range:U+0000-00FF,U+2000-206F}}
*{{box-sizing:border-box}}html,body{{margin:0}}
body{{background:#a14228;color:#fff;font-family:M,system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
a{{color:inherit}}
.wrap{{max-width:1280px;margin:0 auto;padding:20px 16px 48px}}
.back{{display:inline-flex;gap:8px;align-items:center;text-decoration:none;font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;opacity:.85}}
.back:hover{{opacity:1}}
h1{{font-size:clamp(26px,5vw,48px);font-weight:800;line-height:1.05;margin:22px 0 8px;letter-spacing:-.01em}}
.meta{{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#a7e0fb}}
.meta a{{text-decoration:underline;text-underline-offset:3px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px;margin-top:24px}}
@media(min-width:700px){{.grid{{grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}}}}
.grid button{{all:unset;cursor:zoom-in;display:block;aspect-ratio:1;overflow:hidden;border-radius:10px;background:#5c2112}}
.grid img{{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s}}
.grid button:hover img{{transform:scale(1.04)}}
.grid button:focus-visible{{outline:2px solid #a7e0fb;outline-offset:2px}}
#lb{{position:fixed;inset:0;background:rgba(20,6,2,.96);display:none;z-index:9;touch-action:pan-y}}
#lb.on{{display:block}}
#lb img{{position:absolute;inset:0;margin:auto;max-width:100%;max-height:100%;object-fit:contain;user-select:none;-webkit-user-drag:none}}
#lb .b{{position:absolute;border:0;background:rgba(255,255,255,.1);color:#fff;width:48px;height:48px;border-radius:50%;font:600 22px M,sans-serif;cursor:pointer}}
#lb .b:hover{{background:rgba(255,255,255,.2)}}
#x{{top:max(12px,env(safe-area-inset-top));right:12px}}#p{{left:12px;top:50%;margin-top:-24px}}#n{{right:12px;top:50%;margin-top:-24px}}
#c{{position:absolute;left:0;right:0;bottom:max(14px,env(safe-area-inset-bottom));text-align:center;font-size:13px;font-weight:600;letter-spacing:.08em;opacity:.8}}
#c a{{margin-left:14px}}
@media(hover:none){{#p,#n{{display:none}}}}
footer{{margin-top:36px;font-size:13px;opacity:.75}}
</style></head><body>
<div class="wrap">
<a class="back" href="/padel/foto">← Фото и видео</a>
<h1>{title}</h1>
<div class="meta">{date} · {n} фото{credit}{album}</div>
<div class="grid" id="g">{items}</div>
<footer>Лига РЕ:КОРТС · Зимний Кубок · <a href="/padel/">sibhl.ru/padel</a></footer>
</div>
<div id="lb" role="dialog" aria-modal="true" aria-label="Просмотр фото"><img id="im" alt="">
<button class="b" id="x" aria-label="Закрыть">✕</button><button class="b" id="p" aria-label="Предыдущее">‹</button><button class="b" id="n" aria-label="Следующее">›</button>
<div id="c"><span id="k"></span><a id="dl" download>Скачать</a></div></div>
<script>
const D='/padel/img/otchety/{slug}/',F={files};let i=0;
const lb=document.getElementById('lb'),im=document.getElementById('im'),k=document.getElementById('k'),dl=document.getElementById('dl');
function show(j){{i=(j+F.length)%F.length;im.src=D+F[i];k.textContent=(i+1)+' / '+F.length;dl.href=D+F[i];
 new Image().src=D+F[(i+1)%F.length];new Image().src=D+F[(i-1+F.length)%F.length]}}
function open_(j){{show(j);lb.classList.add('on');document.body.style.overflow='hidden';history.pushState({{lb:1}},'')}}
function close_(){{if(!lb.classList.contains('on'))return;lb.classList.remove('on');document.body.style.overflow=''}}
document.getElementById('g').addEventListener('click',e=>{{const b=e.target.closest('button');if(b)open_(+b.dataset.i)}});
document.getElementById('x').onclick=()=>history.back();
document.getElementById('p').onclick=()=>show(i-1);document.getElementById('n').onclick=()=>show(i+1);
im.onclick=e=>{{const r=im.getBoundingClientRect();show(e.clientX<r.left+r.width/2?i-1:i+1)}};
addEventListener('popstate',close_);
addEventListener('keydown',e=>{{if(!lb.classList.contains('on'))return;if(e.key==='Escape')history.back();if(e.key==='ArrowLeft')show(i-1);if(e.key==='ArrowRight')show(i+1)}});
let sx=null;lb.addEventListener('touchstart',e=>{{sx=e.touches[0].clientX}},{{passive:true}});
lb.addEventListener('touchend',e=>{{if(sx===null)return;const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>40)show(d<0?i+1:i-1);sx=null}});
</script></body></html>
'''


def main(slug, title, date, album='', credit=''):
    man = json.loads((ROOT / 'img/otchety/manifest.json').read_text())
    rep = next(r for r in man if r['slug'] == slug)
    files = [p['f'] for p in rep['photos']]
    items = ''.join(f'<button data-i="{k}" aria-label="Фото {k+1}"><img src="/padel/img/otchety/{slug}/t/{f}" alt="" loading="lazy" decoding="async"></button>' for k, f in enumerate(files))
    e = html.escape
    out = TPL.format(title=e(title), date=e(date), n=len(files), slug=slug, cover=files[0], items=items,
                     files=json.dumps(files),
                     credit=(' · ' + e(credit)) if credit else '',
                     album=f' · <a href="{e(album)}" target="_blank" rel="noopener">альбом фотографа</a>' if album else '')
    (ROOT / 'otchety').mkdir(exist_ok=True)
    (ROOT / 'otchety' / f'{slug}.html').write_text(out, encoding='utf-8')
    print('otchety/%s.html' % slug, len(files))


if __name__ == '__main__':
    main(*sys.argv[1:])
