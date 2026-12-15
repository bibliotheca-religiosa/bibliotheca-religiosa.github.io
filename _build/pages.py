#!/usr/bin/env python3
"""Convierte cada PDF en imágenes de página con marca de agua, para el visor «hojear».

Uso (desde la raíz):  python3 _build/pages.py [de,fr,...]   (fuente: variable WM_FONT)
Escribe opuscula/hojas/<slug>/<lang>/001.jpg ... y añade "leaves" a data.json.
Necesita pdftoppm (poppler) y Pillow.
"""
import json, os, sys, subprocess, tempfile, glob
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Uso: python3 _build/pages.py [lenguas separadas por coma, p. ej. de]  (sin argumento: todas)
ONLY = sys.argv[1].split(',') if len(sys.argv) > 1 else None
FONT = os.environ.get('WM_FONT', os.path.expanduser('~/ttf/Cinzel%5Bwght%5D.ttf'))
WM_TEXT = 'BIBLIOTHECA · RELIGIOSA'          # marca de agua diagonal
WM_FOOT = 'bibliotheca-religiosa.github.io'  # línea al pie
WM_COLOR = (110, 31, 43)                     # granate
WM_ALPHA = 30                                # 0-255: discreta
DPI = 130                                    # 5,5 in → 715 px de ancho
SKIP = 2                                     # tapa + página blanca: no se muestran en el visor

def watermark(im, color=WM_COLOR):
    w, h = im.size
    layer = Image.new('RGBA', (w * 2, w * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    font = ImageFont.truetype(FONT, int(w * 0.075))
    tw = d.textlength(WM_TEXT, font=font)
    d.text(((w * 2 - tw) / 2, w - w * 0.05), WM_TEXT, font=font, fill=color + (WM_ALPHA,))
    layer = layer.rotate(55, resample=Image.BICUBIC)
    base = im.convert('RGBA')
    base.alpha_composite(layer, (int((w - w * 2) / 2), int((h - w * 2) / 2)))
    d = ImageDraw.Draw(base)
    f2 = ImageFont.truetype(FONT, int(w * 0.018))
    t2 = d.textlength(WM_FOOT, font=f2)
    d.text(((w - t2) / 2, h - w * 0.032), WM_FOOT, font=f2, fill=color + (70,))
    return base.convert('RGB')

def main():
    data = json.load(open(os.path.join(ROOT, '_build', 'data.json'), encoding='utf-8'))
    for c in data['collections']:
        if c.get('kind') == 'documenta':
            continue  # los Documenta se hojean desde el PDF (pdf.js), sin imágenes
        # color de la colección (granate por defecto)
        h = c.get('color', '#6E1F2B').lstrip('#')
        col = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        for it in c['items']:
            it.setdefault('leaves', {})
            key = it['slug']['fr'] if 'fr' in it['slug'] else next(iter(it['slug'].values()))
            for lang, pdf in it['pdf'].items():
                if ONLY and lang not in ONLY:
                    continue
                if lang in (it.get('leaves') or {}) and not os.environ.get('FORCE'):
                    continue  # ya generadas; FORCE=1 para rehacerlas
                out = os.path.join(ROOT, c['id'], 'hojas', key, lang)
                os.makedirs(out, exist_ok=True)
                for f in glob.glob(out + '/*.jpg'):
                    os.remove(f)
                with tempfile.TemporaryDirectory() as tmp:
                    subprocess.run(['pdftoppm', '-r', str(DPI), '-jpeg', '-jpegopt', 'quality=95',
                                    os.path.join(ROOT, pdf), tmp + '/p'], check=True)
                    files = sorted(glob.glob(tmp + '/p-*.jpg'))
                    files = files[SKIP:]
                    for n, f in enumerate(files, 1):
                        watermark(Image.open(f), col).save(f'{out}/{n:03d}.jpg', quality=62, optimize=True, progressive=True)
                it['leaves'] = it.get('leaves') or {}; it['leaves'][lang] = {'dir': f'{c["id"]}/hojas/{key}/{lang}', 'n': len(files)}
                print(c['id'], key, lang, len(files))
    json.dump(data, open(os.path.join(ROOT, '_build', 'data.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
