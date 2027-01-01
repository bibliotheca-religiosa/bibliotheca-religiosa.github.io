#!/usr/bin/env python3
"""Índice de búsqueda de los Documenta: un JSON por lengua con el texto de cada página.

Uso (desde la raíz):  python3 _build/search_index.py
Escribe documenta/buscar/index-<lang>.json. Ejecutar de nuevo cada vez que se añade
o cambia un PDF de los Documenta. Necesita pdftotext (poppler).

Formato: {"docs": [[título, ruta de la ficha], ...],
          "e": [[doc, página del visor, "nº de párrafo" o "", texto], ...]}
La página del visor descuenta la tapa y la página blanca (como el visor).
"""
import json, os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = json.load(open(os.path.join(ROOT, '_build', 'data.json'), encoding='utf-8'))
SKIP = 2                                  # tapa + blanca
PARA = re.compile(r'^\s*(\d{1,4})\)\s+')  # párrafos numerados: «13) …»

CJK = re.compile('[\u2014\u2018-\u201d\u2026\u3000-\u9fff\uff00-\uffef]')

def plain(s):
    return re.sub(r'<[^>]+>', '', s)

def pages_text(pdf):
    out = subprocess.run(['pdftotext', '-enc', 'UTF-8', pdf, '-'], capture_output=True, text=True).stdout
    return out.split('\f')

def clean_lines(txt):
    lines = [l.rstrip() for l in txt.split('\n')]
    keep = []
    for l in lines:
        s = l.strip()
        if not s or re.fullmatch(r'\d{1,4}', s):        # folios y llamadas de nota sueltas
            continue
        keep.append(s)
    # quitar el título corriente (primera línea corta en mayúsculas o igual a la última)
    if keep and len(keep[0]) < 60 and (keep[0].isupper() or len(keep[0].split()) <= 6):
        keep = keep[1:]
    return keep

def join(lines):
    t = ''
    for l in lines:
        if t.endswith(('-', '‐')) and l[:1].islower():
            t = t[:-1] + l
        elif t and CJK.match(t[-1]) and CJK.match(l[:1]) and max(t[-1], l[0]) > '\u3000':   # chino: sin espacio entre líneas
            t += l
        else:
            t = (t + ' ' + l) if t else l
    return re.sub(r'\s+', ' ', t).strip()

def segments(lines):
    """Divide una página en párrafos numerados; el texto anterior al primero va sin número."""
    segs, num, cur = [], '', []
    for l in lines:
        m = PARA.match(l)
        if m:
            if cur:
                segs.append((num, join(cur)))
            num, cur = m.group(1), [l]
        else:
            cur.append(l)
    if cur:
        segs.append((num, join(cur)))
    return [(n, t) for n, t in segs if len(t) > 3]

def _doc(pdf):
    return [(p, n, t) for p, txt in enumerate(pages_text(os.path.join(ROOT, pdf))[SKIP:], 1)
            for n, t in segments(clean_lines(txt))]

def main():
    langs, jobs = {}, []
    for c in DATA['collections']:
        if c.get('kind') != 'documenta':
            continue
        for it in c['items']:
            if it.get('noindex'):               # fuera del buscador y de Google (anexos de las Reminiscencias)
                continue
            for lang, pdf in it['pdf'].items():
                L = langs.setdefault(lang, {'docs': [], 'e': []})
                jobs.append((L, len(L['docs']), pdf))
                L['docs'].append([plain(it['title'][lang]), f"{lang}/{c['id']}/{it['slug'][lang]}/"])
    # un proceso por núcleo; el orden del índice no cambia
    import multiprocessing, sys, types
    if __name__ not in sys.modules:             # cargado desde build.py
        m = types.ModuleType(__name__); m.__dict__.update(globals()); sys.modules[__name__] = m
    with multiprocessing.get_context('fork').Pool() as pool:
        for (L, di, _), segs in zip(jobs, pool.imap(_doc, [j[2] for j in jobs])):
            L['e'].extend([di, p, n, t] for p, n, t in segs)
    os.makedirs(os.path.join(ROOT, 'documenta', 'buscar'), exist_ok=True)
    for lang, L in langs.items():
        path = os.path.join(ROOT, 'documenta', 'buscar', f'index-{lang}.json')
        json.dump(L, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(lang, len(L['docs']), 'documentos', len(L['e']), 'fragmentos', os.path.getsize(path) // 1024, 'KB')

if __name__ == '__main__':
    main()
