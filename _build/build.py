#!/usr/bin/env python3
"""Genera el sitio estático de Bibliotheca Religiosa a partir de _build/data.json.

Uso (desde la raíz del repositorio):  python3 _build/build.py
Para añadir un opúsculo: copiar PDF a opuscula/pdf/, tapa a opuscula/img/,
añadir la entrada en data.json y volver a ejecutar este script.
Para añadir una colección: nueva entrada en "collections" (id = carpeta).
"""
import json, os, html, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, '_build', 'data.json'), encoding='utf-8'))
SITE = 'https://bibliotheca-religiosa.github.io'
LANGS = ['es', 'it', 'fr', 'en']

def ver(path):
    # sufijo ?v=… para que el navegador no use una hoja de estilo vieja
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:8]
LNAME = {'es': 'Español', 'it': 'Italiano', 'fr': 'Français', 'en': 'English'}

T = {
 'tagline': {'es': 'Estudios sobre la vida religiosa y el derecho canónico',
             'it': 'Studi sulla vita religiosa e sul diritto canonico',
             'fr': 'Études sur la vie religieuse et le droit canonique',
             'en': 'Studies on religious life and canon law'},
 'langs': {'es': 'Publicaciones en español, italiano, francés e inglés.',
           'it': 'Pubblicazioni in italiano, spagnolo, francese e inglese.',
           'fr': 'Publications en français, italien, espagnol et anglais.',
           'en': 'Publications in English, Italian, Spanish and French.'},
 'collections': {'es': 'Colecciones', 'it': 'Collane', 'fr': 'Collections', 'en': 'Collections'},
 'opus': {'es': 'Opúsculo', 'it': 'Opuscolo', 'fr': 'Opuscule', 'en': 'Opusculum'},
 'n_opus': {'es': ('opúsculo', 'opúsculos'), 'it': ('opuscolo', 'opuscoli'),
            'fr': ('opuscule', 'opuscules'), 'en': ('opusculum', 'opuscula')},
 'download': {'es': 'Descargar el PDF', 'it': 'Scarica il PDF', 'fr': 'Télécharger le PDF', 'en': 'Download the PDF'},
 'pages': {'es': 'páginas', 'it': 'pagine', 'fr': 'pages', 'en': 'pages'},
 'other': {'es': 'En otras lenguas', 'it': 'In altre lingue', 'fr': 'En d’autres langues', 'en': 'In other languages'},
 'toc': {'es': 'Índice', 'it': 'Indice', 'fr': 'Sommaire', 'en': 'Contents'},
 'chapter': {'es': 'Capítulo', 'it': 'Capitolo', 'fr': 'Chapitre', 'en': 'Chapter'},
 'excerpt': {'es': 'Comienzo de la introducción', 'it': 'Inizio dell’introduzione',
             'fr': 'Début de l’introduction', 'en': 'Opening of the introduction'},
 'about': {'es': 'Sobre la autora', 'it': 'L’autrice', 'fr': 'À propos de l’autrice', 'en': 'About the author'},
 'orig': {'es': {'fr': 'Texto original en francés'}, 'it': {'fr': 'Testo originale in francese'},
          'fr': {'fr': 'Texte original'}, 'en': {'fr': 'Original text in French'}},
 'transl': {'es': 'Traducción del francés', 'it': 'Traduzione dal francese', 'fr': '', 'en': 'Translated from the French'},
 'browse': {'es': 'Hojear el libro', 'it': 'Sfoglia il libro', 'fr': 'Feuilleter le livre', 'en': 'Browse the book'},
 'prev': {'es': 'Anterior', 'it': 'Precedente', 'fr': 'Précédente', 'en': 'Previous'},
 'next': {'es': 'Siguiente', 'it': 'Successiva', 'fr': 'Suivante', 'en': 'Next'},
 'back': {'es': 'Volver a la ficha', 'it': 'Torna alla scheda', 'fr': 'Retour à la fiche', 'en': 'Back to details'},
 'home': {'es': 'Inicio', 'it': 'Home', 'fr': 'Accueil', 'en': 'Home'},
 'motto_ref': {'es': 'Ef 1, 10', 'it': 'Ef 1,10', 'fr': 'Ep 1, 10', 'en': 'Eph 1:10'},
 'see_coll': {'es': 'Ver la colección', 'it': 'Vedi la collana', 'fr': 'Voir la collection', 'en': 'View the collection'},
 'read': {'es': 'Ver la ficha', 'it': 'Vai alla scheda', 'fr': 'Voir la fiche', 'en': 'View details'},
 'cover': {'es': 'Tapa de', 'it': 'Copertina di', 'fr': 'Couverture de', 'en': 'Cover of'},
}

def e(s):
    return html.escape(s, quote=True)

def rel(depth, path):
    return '../' * depth + path

def page(lang, depth, title, desc, body, alts, ogimg=None, canon='', cls=''):
    """alts: dict lang -> path (relative to site root) of the same page in each language."""
    p = lambda x: rel(depth, x)
    switch = ' '.join(
        f'<a href="{p(alts[l])}" lang="{l}" hreflang="{l}"' + (' aria-current="true"' if l == lang else '') + f'>{l.upper()}</a>'
        for l in LANGS if l in alts)
    hreflang = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{alts[l]}">' for l in alts)
    og = f'<meta property="og:image" content="{SITE}/{ogimg}">' if ogimg else ''
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{og}
<link rel="canonical" href="{SITE}/{canon}">
{hreflang}
<link rel="icon" href="{p('assets/img/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{p('assets/img/favicon.ico')}" sizes="any">
<link rel="apple-touch-icon" href="{p('assets/img/favicon-180.png')}">
<link rel="stylesheet" href="{p('assets/fonts.css')}?v={ver('assets/fonts.css')}?v={ver('assets/fonts.css')}">
<link rel="stylesheet" href="{p('assets/site.css')}?v={ver('assets/site.css')}?v={ver('assets/site.css')}">
</head>
<body class="{cls}">
<header class="top">
<a class="brand" href="{p(lang + '/')}">Bibliotheca Religiosa</a>
<nav class="menu">{menu(lang, depth)}</nav>
<nav class="langs" aria-label="{ {'es':'Idioma','it':'Lingua','fr':'Langue','en':'Language'}[lang] }">{switch}</nav>
</header>
<main>
{body}
</main>
<footer>
<div class="fin">
<a class="brand" href="{p(lang + '/')}">Bibliotheca Religiosa</a>
<p class="ftag">{T['tagline'][lang]}</p>
</div>
<nav class="fmenu">{menu(lang, depth)}</nav>
<nav class="flangs">{switch}</nav>
</footer>
</body>
</html>
'''

def menu(lang, depth):
    items = [(f'{lang}/', T['home'][lang])] + [(f"{lang}/{c['id']}/", c['short']) for c in DATA['collections']]
    return ''.join(f'<a href="{rel(depth, h)}">{t}</a>' for h, t in items)

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)

def fsize(path):
    b = os.path.getsize(os.path.join(ROOT, path))
    return f'{b / 1048576:.1f} MB'.replace('.', ',')

def item_path(coll, it, lang):
    return f"{lang}/{coll['id']}/{it['slug'][lang]}/"

def n_items(coll, lang):
    n = len(coll['items'])
    w = T['n_opus'][lang][0 if n == 1 else 1]
    return f'{n} {w}'

def cover(it, lang, depth, cls='cover'):
    return (f'<img class="{cls}" src="{rel(depth, it["cover"][lang])}" '
            f'alt="{e(T["cover"][lang] + " " + it["title"][lang])}" width="825" height="1275" loading="lazy">')

# ---------- raíz: elección de lengua ----------
def build_root():
    rows = '\n'.join(
        f'<li><a href="{l}/" lang="{l}" hreflang="{l}"><span class="ln">{LNAME[l]}</span>'
        f'<span class="tl">{T["tagline"][l]}</span></a></li>' for l in LANGS)
    alts = {l: f'{l}/' for l in LANGS}
    hreflang = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/{l}/">' for l in LANGS)
    write('index.html', f'''<!DOCTYPE html>
<html lang="la">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bibliotheca Religiosa</title>
<meta name="description" content="{e(T['tagline']['es'])} · {e(T['tagline']['fr'])}">
<link rel="canonical" href="{SITE}/">
{hreflang}
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="assets/img/favicon-180.png">
<link rel="stylesheet" href="assets/fonts.css?v={ver('assets/fonts.css')}">
<link rel="stylesheet" href="assets/site.css?v={ver('assets/site.css')}">
</head>
<body class="root">
<main>
<h1 class="libname">Bibliotheca<br>Religiosa</h1>
<div class="rule"></div>
<ul class="choose">
{rows}
</ul>
</main>
</body>
</html>
''')
    # atajos /opuscula/ etc.: elección de lengua para cada colección
    for c in DATA['collections']:
        rows = '\n'.join(f'<li><a href="../{l}/{c["id"]}/" lang="{l}"><span class="ln">{LNAME[l]}</span></a></li>' for l in LANGS)
        write(f'{c["id"]}/index.html', f'''<!DOCTYPE html>
<html lang="la">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(c['name'])} · Bibliotheca Religiosa</title>
<link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../assets/fonts.css?v={ver('assets/fonts.css')}">
<link rel="stylesheet" href="../assets/site.css?v={ver('assets/site.css')}">
</head>
<body class="root">
<main>
<img class="clogo" src="../{c['logo']}" alt="{e(c['name'])}" width="551" height="64">
<ul class="choose short">
{rows}
</ul>
</main>
</body>
</html>
''')

# ---------- portada de la biblioteca ----------
def build_home(lang):
    cards = []
    for c in DATA['collections']:
        books = ''.join(f'''<a class="book-card" href="{c['id']}/{it['slug'][lang]}/">{cover(it, lang, 1, "thumb")}
<span class="bc-num">{it['num']}</span><span class="bc-title">{e(it['title'][lang])}</span>
<span class="bc-sub">{e(it['subtitle'][lang])}</span></a>''' for it in c['items'])
        cards.append(f'''<section class="coll">
<a class="clogo-link" href="{c['id']}/"><img class="clogo" src="../{c['logo']}" alt="{e(c['name'])}" width="551" height="64"></a>
<p class="cdesc">{c['desc'][lang]}</p>
<div class="books">{books}</div>
<p class="center"><a class="button ghost" href="{c['id']}/">{T['see_coll'][lang]}</a></p>
</section>''')
    langs = ' '.join(f'<a href="../{l}/" lang="{l}"' + (' aria-current="true"' if l == lang else '') + f'>{LNAME[l]}</a>' for l in LANGS)
    body = f'''<section class="band band-cream hero">
<h1 class="libname">Bibliotheca<br>Religiosa</h1>
<div class="rule"></div>
<p class="tagline">{T['tagline'][lang]}</p>
</section>
<section class="band band-red">
<blockquote class="motto"><p>Instaurare omnia in Christo</p><cite>{T['motto_ref'][lang]}</cite></blockquote>
</section>
<section class="band band-white">
<h2 class="label center">{T['collections'][lang]}</h2>
{''.join(cards)}
</section>
<section class="band band-black">
<p class="small">{T['langs'][lang]}</p>
<p class="biglangs">{langs}</p>
</section>'''
    write(f'{lang}/index.html', page(lang, 1, 'Bibliotheca Religiosa', T['tagline'][lang], body,
                                     {l: f'{l}/' for l in LANGS}, canon=f'{lang}/', cls='home'))

# ---------- página de colección ----------
def build_collection(lang, c):
    rows = []
    for it in c['items']:
        href = it['slug'][lang] + '/'
        rows.append(f'''<li class="entry">
<a href="{href}">{cover(it, lang, 2, 'thumb')}</a>
<div>
<p class="num">{T['opus'][lang]} {it['num']}</p>
<h2 class="ititle"><a href="{href}">{e(it['title'][lang])}</a></h2>
<p class="isub">{e(it['subtitle'][lang])}</p>
<p class="iauth">{e(it['author'])}</p>
<p class="ilinks"><a href="{href}">{T['read'][lang]}</a> · <a href="../../{it['pdf'][lang]}" download>PDF</a></p>
</div>
</li>''')
    body = f'''<div class="chead">
<h1><img class="clogo big" src="../../{c['logo']}" alt="{e(c['name'])}" width="551" height="64"></h1>
<p class="cdesc">{c['desc'][lang]}</p>
</div>
<ol class="entries">
{''.join(rows)}
</ol>'''
    write(f'{lang}/{c["id"]}/index.html',
          page(lang, 2, f'{c["name"]} · Bibliotheca Religiosa', c['desc'][lang], body,
               {l: f'{l}/{c["id"]}/' for l in LANGS}, canon=f'{lang}/{c["id"]}/'))

# ---------- ficha de un opúsculo ----------
def build_item(lang, c, it):
    d = 3
    toc = '\n'.join(
        (f'<li><span class="tn">{T["chapter"][lang]} {n}</span>{e(t)}</li>' if n else f'<li class="plain">{e(t)}</li>')
        for n, t in it['toc'][lang])
    others = '\n'.join(
        f'<li><a href="{rel(d, it["pdf"][l])}" download lang="{l}">{LNAME[l]}</a> · '
        f'<a href="{rel(d, item_path(c, it, l))}" lang="{l}"><i>{e(it["title"][l])}</i></a></li>'
        for l in LANGS if l != lang)
    origin = T['orig'][lang].get(it['orig'], '') if lang == it['orig'] else T['transl'][lang]
    about = '\n'.join(f'<p>{p}</p>' for p in it['about'][lang])
    body = f'''<p class="crumb"><a href="../">{c['name']}</a></p>
<article class="book">
<div class="bcover">{cover(it, lang, d)}</div>
<div class="binfo">
<p class="num">{T['opus'][lang]} {it['num']}</p>
<h1 class="btitle">{e(it['title'][lang])}</h1>
<p class="bsub">{e(it['subtitle'][lang])}</p>
<p class="bauth">{e(it['author'])}</p>
<p class="dl"><a class="button" href="{rel(d, it['pdf'][lang])}" download>{T['download'][lang]}</a>{(' <a class="button ghost" href="hojear/">' + T['browse'][lang] + '</a>') if it.get('leaves') else ''}
<span class="meta">{it['pages'][lang]} {T['pages'][lang]} · {fsize(it['pdf'][lang])}{' · ' + origin if origin else ''}</span></p>
<h2 class="label">{T['other'][lang]}</h2>
<ul class="others">
{others}
</ul>
</div>
</article>
<section class="text">
<h2 class="label">{T['toc'][lang]}</h2>
<ol class="toc">
{toc}
</ol>
<h2 class="label">{T['excerpt'][lang]}</h2>
<blockquote class="excerpt"><p>{it['excerpt'][lang]}</p></blockquote>
<h2 class="label">{T['about'][lang]}</h2>
<div class="about">
{about}
</div>
</section>'''
    title = f'{it["title"][lang]} · {c["name"]}'
    write(item_path(c, it, lang) + 'index.html',
          page(lang, d, title, it['subtitle'][lang], body,
               {l: item_path(c, it, l) for l in LANGS}, ogimg=it['cover'][lang], canon=item_path(c, it, lang)))

def build_viewer(lang, c, it):
    if not it.get('leaves'):
        return
    d = 4
    lv = it['leaves'][lang]
    body = f'''<div class="viewer" data-dir="{rel(d, lv['dir'])}/" data-n="{lv['n']}">
<div class="vbar">
<a class="vback" href="../">← {T['back'][lang]}</a>
<span class="vtitle"><i>{e(it['title'][lang])}</i></span>
<span class="vcount" aria-live="polite"></span>
</div>
<div class="stage" oncontextmenu="return false">
<button class="vnav vprev" aria-label="{T['prev'][lang]}">‹</button>
<div class="spread"><img class="leaf l" alt=""><img class="leaf r" alt=""></div>
<button class="vnav vnext" aria-label="{T['next'][lang]}">›</button>
</div>
<input class="vrange" type="range" min="1" max="{lv['n']}" value="1" aria-label="Página">
</div>
<script src="{rel(d, 'assets/hojear.js')}?v={ver('assets/hojear.js')}?v={ver('assets/hojear.js')}"></script>'''
    write(item_path(c, it, lang) + 'hojear/index.html',
          page(lang, d, f'{T["browse"][lang]} · {it["title"][lang]}', it['subtitle'][lang], body,
               {l: item_path(c, it, l) + 'hojear/' for l in LANGS}, canon=item_path(c, it, lang) + 'hojear/'))

build_root()
for lang in LANGS:
    build_home(lang)
    for c in DATA['collections']:
        build_collection(lang, c)
        for it in c['items']:
            build_item(lang, c, it)
            build_viewer(lang, c, it)
print('ok')
