#!/usr/bin/env python3
"""Genera p/<id>.html para cada prenda (vista previa con foto y precio al compartir)
y actualiza sitemap.xml. Lo corre GitHub Actions cada vez que cambia datos.json."""
import json, html, os, glob
from datetime import date

BASE = 'https://ashenco-catalogo.github.io/'
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(root, 'datos.json'), encoding='utf-8'))
os.makedirs(os.path.join(root, 'p'), exist_ok=True)

def cop(n):
    return '$' + f'{int(n or 0):,}'.replace(',', '.')

items = []
for sec in ('productos', 'ultima', 'reserva', 'pronto'):
    for p in d.get(sec) or []:
        if p and p.get('id') and p.get('n'):
            items.append(p)

keep = set()
for p in items:
    pid = p['id']
    img = ((p.get('fs') or [None])[0]) or p.get('f') or 'img/og.jpg'
    precio = cop(p.get('p')) if p.get('p') else 'Consultar'
    desc = (p.get('d') or p['n']).rstrip('. ') + ' · ' + precio + ' · Pagas al recibir, envío a toda Colombia.'
    dest = BASE + '#p/' + pid
    e = lambda s: html.escape(str(s), quote=True)
    page = f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<title>{e(p['n'])} · ashen co.</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(BASE + 'p/' + pid + '.html')}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="ashen co.">
<meta property="og:title" content="{e(p['n'])} · {e(precio)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(BASE + img)}">
<meta property="og:url" content="{e(BASE + 'p/' + pid + '.html')}">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0;url={e(dest)}">
<script>location.replace({json.dumps(dest)})</script>
</head><body><a href="{e(dest)}">{e(p['n'])} · ashen co.</a></body></html>
'''
    fn = os.path.join(root, 'p', pid + '.html')
    keep.add(os.path.abspath(fn))
    old = open(fn, encoding='utf-8').read() if os.path.exists(fn) else None
    if old != page:
        open(fn, 'w', encoding='utf-8').write(page)

# borrar páginas de prendas que ya no existen
for f in glob.glob(os.path.join(root, 'p', '*.html')):
    if os.path.abspath(f) not in keep:
        os.remove(f)

urls = [BASE, BASE + 'privacidad.html'] + [BASE + 'p/' + p['id'] + '.html' for p in items]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += ''.join(f'  <url><loc>{html.escape(u)}</loc></url>\n' for u in urls) + '</urlset>\n'
open(os.path.join(root, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
print(len(items), 'páginas')
