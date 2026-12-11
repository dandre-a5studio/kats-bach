#!/usr/bin/env python3
"""Build the live website (index.html) from the design source.

    python3 scripts/build_site.py

Reads  design/Kats Cabo Crew - Playground v3.dc.html  (the editable design)
Writes index.html                                     (what Vercel serves)

It changes exactly three things, and nothing else:
  1. Adds the page title, favicon, share-preview (Open Graph) and Safari
     bar-color tags to <head>.
  2. Rewrites image paths from public/... to assets/... (see CLAUDE.md:
     Vercel treats a top-level public/ folder as the whole site).
  3. Nothing in the page body; layout and content come from the design as-is.

support.js is NOT rebuilt here: the root support.js is the design's
support.js with its three unpkg.com URLs pointed at ./vendor/ instead.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'design' / 'Kats Cabo Crew - Playground v3.dc.html'
DST = ROOT / 'index.html'
URL = 'https://kats-bach.vercel.app'

HEAD = f'''<meta charset="utf-8">
<title>Katlin’s Bach Weekend · Cabo San Lucas</title>
<meta name="description" content="Katlin’s bachelorette weekend in Cabo San Lucas, January 14–17, 2027: the crew, the villa, the rooms, the itinerary, what to wear and what to pack.">
<meta name="theme-color" content="#fee9f0">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}/">
<meta property="og:title" content="Katlin’s Bach Weekend">
<meta property="og:description" content="Cabo San Lucas · January 14–17, 2027">
<meta property="og:image" content="{URL}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Katlin’s Bach Weekend in script lettering beside two palm trees on pink and cream stripes">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Katlin’s Bach Weekend">
<meta name="twitter:description" content="Cabo San Lucas · January 14–17, 2027">
<meta name="twitter:image" content="{URL}/og-image.jpg">'''


def main():
    s = SRC.read_text(encoding='utf-8')
    if __import__('re').search(r'/_blob/[0-9a-f]+', s):
        raise SystemExit('the design file contains canvas upload addresses (/_blob/...), which do not load on the live site.\n'
                         'Copy the design back from the canvas with:  python3 scripts/canvas.py pull <canvas Main.dc.html>')
    assert s.count('<meta charset="utf-8">') == 1, 'expected one <meta charset> in the design file'
    s = s.replace('<meta charset="utf-8">', HEAD, 1)
    s = s.replace("'public/", "'assets/").replace('"public/', '"assets/').replace('(public/', '(assets/')
    assert 'public/' not in s, 'an image path still points at public/; update the rewrite above'
    missing = sorted({p for p in __import__('re').findall(r'assets/[A-Za-z0-9_./-]+', s) if not (ROOT / p).is_file()})
    if missing:
        raise SystemExit('these images are used by the design but missing from assets/:\n  ' + '\n  '.join(missing))
    DST.write_text(s, encoding='utf-8')
    print(f'wrote {DST.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
