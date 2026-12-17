#!/usr/bin/env python3
"""Text per page from an epub. Usage: epubtext.py BOOK.epub OUTDIR
Reads the spine in order. If the book marks printed pages (id="page_N" or epub:type="pagebreak"),
each printed page becomes one file; otherwise each spine file is cut into sections of about 3,000
characters. Files are pNNNN.txt in reading order; _pages.tsv maps each file to its printed page
(or to 'ch:<spine file>#<section>' when there are no printed pages)."""
import sys, os, re, zipfile, html
from xml.etree import ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
z = zipfile.ZipFile(src)
opf = re.search(r'full-path="([^"]+)"', z.read('META-INF/container.xml').decode()).group(1)
base = os.path.dirname(opf)
root = ET.fromstring(z.read(opf))
ns = {'o': 'http://www.idpf.org/2007/opf'}
items = {i.get('id'): i.get('href') for i in root.find('o:manifest', ns)}
spine = [items[r.get('idref')] for r in root.find('o:spine', ns)]
MARK = re.compile(r'<[^>]+(?:id="page_?(\w+)"|epub:type="pagebreak"[^>]*title="(\w+)")[^>]*>', re.I)
def text(h):
    h = re.sub(r'(?is)<(script|style|head)\b.*?</\1>', '', h)
    h = re.sub(r'(?i)<br\s*/?>|</(p|div|h\d|li|tr|blockquote)>', '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', '', h))
    return re.sub(r'\n\s*\n+', '\n\n', re.sub(r'[ \t\xa0]+', ' ', t)).strip()
whole = [(f, z.read(os.path.join(base, f).replace('\\', '/')).decode('utf-8', 'replace')) for f in spine]
paged = any(MARK.search(h) for _, h in whole)
pages = []  # (label, text)
if paged:
    label = 'front'
    for f, h in whole:
        pos = 0
        for m in MARK.finditer(h):
            pages.append((label, text(h[pos:m.start()]))); label = m.group(1) or m.group(2); pos = m.start()
        pages.append((label, text(h[pos:])))
    merged = []
    for l, t in pages:
        if merged and merged[-1][0] == l: merged[-1] = (l, merged[-1][1] + '\n' + t)
        else: merged.append((l, t))
    pages = [(l, t) for l, t in merged if t.strip()]
else:
    for f, h in whole:
        t = text(h); n = 0
        while t:
            cut = len(t) if len(t) <= 3500 else (t.rfind('\n', 0, 3000) + 1 or 3000)
            n += 1; pages.append((f'ch:{os.path.basename(f)}#{n}', t[:cut].strip())); t = t[cut:]
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, '_pages.tsv'), 'w') as tsv:
    for i, (l, t) in enumerate(pages, 1):
        open(os.path.join(out, f'p{i:04d}.txt'), 'w').write(t + '\n'); tsv.write(f'{i}\t{l}\n')
print(f'{len(pages)} files, printed pages: {"yes" if paged else "no"}')
