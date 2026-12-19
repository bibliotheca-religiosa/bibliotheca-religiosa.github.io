#!/usr/bin/env python3
"""Pone la marca de agua del sitio en los PDF de descarga.

La misma marca que las hojas del visor (pages.py): «BIBLIOTHECA · RELIGIOSA» en
diagonal, muy tenue, en el color de la serie, y «bibliotheca-religiosa.github.io»
al pie. Se dibuja con contornos vectoriales (no es texto: no se copia, no
entra en el buscador) como un único Form XObject reutilizado en todas las
páginas, de modo que el PDF apenas crece.

No se marcan la tapa (página 1) ni las páginas en blanco.
Es idempotente: un PDF ya marcado (/BRWatermark en sus metadatos) se salta.

Uso (desde la raíz):
    python3 _build/watermark.py                 # todos los */pdf/*.pdf
    python3 _build/watermark.py a.pdf b.pdf     # solo esos
    python3 _build/watermark.py --out DIR a.pdf # escribe copias en DIR (muestras)
Necesita pikepdf, reportlab, fonttools[woff], Pillow y pdftoppm (pip install pikepdf reportlab fonttools brotli).
"""
import glob, io, os, subprocess, sys, tempfile
import pikepdf
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.environ.get('WM_FONT', os.path.join(ROOT, 'assets', 'fonts', 'cinzel-normal-latin.woff2'))
WM_TEXT = 'BIBLIOTHECA · RELIGIOSA'
WM_FOOT = 'bibliotheca-religiosa.github.io'
WM_ALPHA = 30 / 255      # igual que las hojas del visor
FOOT_ALPHA = 70 / 255
ANGLE = 55
COLORS = {'opuscula': '#6E1F2B', 'sanctis': '#1F3B57', 'iure': '#2F4B3C', 'documenta': '#7E5A1C', 'libri': '#4A2F4F'}
FLAG = '/BRWatermark'


class RLPen(BasePen):
    """Convierte los contornos de fontTools en un trazado de reportlab."""
    def __init__(self, glyphset, path, x, y, s):
        super().__init__(glyphset)
        self.p, self.x, self.y, self.s = path, x, y, s

    def _t(self, pt):
        return self.x + pt[0] * self.s, self.y + pt[1] * self.s

    def _moveTo(self, pt): self.p.moveTo(*self._t(pt))
    def _lineTo(self, pt): self.p.lineTo(*self._t(pt))

    def _curveToOne(self, a, b, c):
        self.p.curveTo(*self._t(a), *self._t(b), *self._t(c))

    def _closePath(self): self.p.close()


class Outliner:
    def __init__(self, path):
        self.f = TTFont(path)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f['head'].unitsPerEm
        self.hmtx = self.f['hmtx']

    def width(self, text, size):
        return sum(self.hmtx[self.cmap[ord(ch)]][0] for ch in text) * size / self.upm

    def draw(self, c, text, x, y, size):
        s = size / self.upm
        path = c.beginPath()
        for ch in text:
            g = self.cmap[ord(ch)]
            self.gs[g].draw(RLPen(self.gs, path, x, y, s))
            x += self.hmtx[g][0] * s
        c.drawPath(path, stroke=0, fill=1)


def overlay_pdf(w, h, color, ol):
    """Una página del tamaño w×h con la marca; devuelve bytes PDF."""
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(w, h))
    c.setFillColor(color)
    c.saveState()
    c.setFillAlpha(WM_ALPHA)
    size = w * 0.075
    c.translate(w / 2, h / 2)
    c.rotate(ANGLE)
    tw = ol.width(WM_TEXT, size)
    ol.draw(c, WM_TEXT, -tw / 2, -size * 0.35, size)
    c.restoreState()
    c.setFillAlpha(FOOT_ALPHA)
    fs = w * 0.018
    ol.draw(c, WM_FOOT, (w - ol.width(WM_FOOT, fs)) / 2, w * 0.016, fs)
    c.showPage()
    c.save()
    return buf.getvalue()


def blank_pages(path):
    """Índices de las páginas en blanco: se rasterizan a baja resolución y se
    busca algún píxel no blanco (los recursos de WeasyPrint son compartidos, así
    que no basta con mirar el diccionario de la página)."""
    out = set()
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['pdftoppm', '-r', '20', '-gray', path, tmp + '/p'], check=True)
        for i, f in enumerate(sorted(glob.glob(tmp + '/p-*.pgm'))):
            if Image.open(f).getextrema()[0] > 235:
                out.add(i)
    return out


def stamp(path, color, ol, dest=None):
    pdf = pikepdf.open(path, allow_overwriting_input=True)
    if FLAG in pdf.docinfo:
        return False  # ya marcado
        return False
    skip = {0} | blank_pages(path)
    forms = {}
    n = 0
    for i, page in enumerate(pdf.pages):
        if i in skip:
            continue
        box = page.trimbox if '/TrimBox' in page.obj else page.mediabox
        x0, y0, x1, y1 = [float(v) for v in box]
        key = (round(x1 - x0, 2), round(y1 - y0, 2))
        if key not in forms:
            src = pikepdf.open(io.BytesIO(overlay_pdf(key[0], key[1], color, ol)))
            forms[key] = pdf.copy_foreign(src.pages[0].as_form_xobject())
        page.add_overlay(forms[key], pikepdf.Rectangle(x0, y0, x1, y1))
        n += 1
    pdf.docinfo[FLAG] = 'bibliotheca-religiosa.github.io'
    pdf.save(dest or path, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
    print(f'{n:4d} páginas marcadas: {dest or path}')
    return True


def main(args=None):
    args = sys.argv[1:] if args is None else args
    outdir = None
    if args[:1] == ['--out']:
        outdir, args = args[1], args[2:]
        os.makedirs(outdir, exist_ok=True)
    files = args or sorted(glob.glob(os.path.join(ROOT, '*', 'pdf', '*.pdf')))
    ol = Outliner(FONT)
    for f in files:
        coll = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(f))))
        color = COLORS.get(coll, COLORS['opuscula'])
        dest = os.path.join(outdir, os.path.basename(f)) if outdir else None
        stamp(f, color, ol, dest)


if __name__ == '__main__':
    main()
