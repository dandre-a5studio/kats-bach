#!/usr/bin/env python3
"""Move the design between this repo and a Claude design canvas, in either direction.

The design file in the repo (design/Kats Cabo Crew - Playground v3.dc.html) names its
pictures by path: public/girls/katlin.jpeg and so on. A design canvas can't load those
paths (most of the page's photos are filled in by its script, and a canvas only finds
pictures written straight into the page). On a canvas every picture has to be an upload
of that canvas, named /_blob/<id>. Uploads belong to one canvas in one Claude account,
so a new canvas needs its own uploads. This script handles all of that.

    python3 scripts/canvas.py prepare           # 1. list the pictures to upload, in batches
    python3 scripts/canvas.py map FILE.json     # 2. record the canvas's upload ids
    python3 scripts/canvas.py build             # 3. write the canvas files to publish
    python3 scripts/canvas.py pull FILE.dc.html # canvas page -> design file (before deploying)
    python3 scripts/canvas.py status            # which canvas the repo is linked to

See CLAUDE.md for the whole procedure, step by step.
"""
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / 'design' / 'Kats Cabo Crew - Playground v3.dc.html'
LINK = ROOT / 'design' / 'canvas-link.json'        # the canvas this repo is linked to, and its uploads
CANVAS_IMAGES = ROOT / 'design' / 'canvas-images'  # canvas-only copies (a canvas refuses .avif)
OUT = ROOT / 'out' / 'canvas'
UPLOADS = OUT / 'uploads'
PROJECT = OUT / 'project'
ARTBOARD = 'Main.dc.html'
BATCH = 25  # the most files one upload call takes
PATH_RE = re.compile(r'public/[A-Za-z0-9_./-]+\.(?:jpe?g|png|gif|webp|svg|avif)')
BLOB_RE = re.compile(r'/_blob/[0-9a-f]+')


def die(msg):
    sys.exit('canvas.py: ' + msg)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def design_paths():
    s = DESIGN.read_text(encoding='utf-8')
    if BLOB_RE.search(s):
        die(f'{DESIGN.name} contains canvas upload addresses (/_blob/...). It must only use public/ paths. '
            'Run `canvas.py pull` on the canvas page instead of copying it in by hand.')
    return s, sorted(set(PATH_RE.findall(s)))


def upload_source(path):
    """The file a canvas gets for one public/ path: the repo's asset, or its canvas-only copy."""
    rel = path[len('public/'):]
    asset = ROOT / 'assets' / rel
    if not asset.is_file():
        die(f'{path} is used by the design but assets/{rel} is missing')
    if asset.suffix == '.avif':
        alt = CANVAS_IMAGES / Path(rel).with_suffix('.webp')
        if not alt.is_file():
            die(f'a canvas can\'t take .avif files: add a .webp copy at {alt.relative_to(ROOT)} '
                f'(python3 -c "from PIL import Image; Image.open(\'{asset.relative_to(ROOT)}\').convert(\'RGB\').save(\'{alt.relative_to(ROOT)}\', quality=82)")')
        return alt
    return asset


def load_link():
    if not LINK.is_file():
        return {'canvas': None, 'assets': {}}
    return json.loads(LINK.read_text(encoding='utf-8'))


def cmd_prepare(args):
    _, paths = design_paths()
    if UPLOADS.exists():
        shutil.rmtree(UPLOADS)
    UPLOADS.mkdir(parents=True)
    files = []
    for p in paths:
        src = upload_source(p)
        flat = p[len('public/'):].replace('/', '__')
        flat = str(Path(flat).with_suffix(src.suffix))
        shutil.copy2(src, UPLOADS / flat)
        files.append({'name': flat, 'path': str((UPLOADS / flat).resolve())})
    batches = [files[i:i + BATCH] for i in range(0, len(files), BATCH)]
    (OUT / 'upload-batches.json').write_text(json.dumps(batches, indent=1))
    print(f'{len(files)} pictures in {len(batches)} batches: {(OUT / "upload-batches.json").relative_to(ROOT)}')
    print('Next: upload each batch to the canvas (the artifact tool\'s upload_asset, `files` = one batch),')
    print('then save the list_assets answer (or the upload answers) as JSON and run: canvas.py map <that file>')


def find_assets(obj, found):
    """Every {sha256, url} pair anywhere in an upload or list_assets answer."""
    if isinstance(obj, dict):
        sha = obj.get('source_sha256') or obj.get('sha256')
        url = obj.get('url')
        if isinstance(sha, str) and isinstance(url, str) and BLOB_RE.fullmatch(url):
            found.setdefault(sha, url)
            if obj.get('sha256'):
                found.setdefault(obj['sha256'], url)
        for v in obj.values():
            find_assets(v, found)
    elif isinstance(obj, list):
        for v in obj:
            find_assets(v, found)


def json_values(text):
    """Every JSON object or list in a saved tool answer, even with notices or several answers around it."""
    dec, i, out = json.JSONDecoder(), 0, []
    while True:
        starts = [j for j in (text.find('{', i), text.find('[', i)) if j >= 0]
        if not starts:
            return out
        j = min(starts)
        try:
            obj, end = dec.raw_decode(text, j)
            out.append(obj)
            i = end
        except ValueError:
            i = j + 1


def cmd_map(args):
    if not args:
        die('usage: canvas.py map FILE.json [FILE2.json ...] [--canvas URL]')
    canvas = None
    if '--canvas' in args:
        i = args.index('--canvas')
        canvas = args[i + 1]
        args = args[:i] + args[i + 2:]
    found = {}
    for f in args:
        for obj in json_values(Path(f).read_text(encoding='utf-8')):
            find_assets(obj, found)
    if not found:
        die('no uploads found in ' + ', '.join(args) + ' (save the whole list_assets answer, JSON included)')
    _, paths = design_paths()
    link = load_link()
    assets, missing = {}, []
    for p in paths:
        h = sha256(upload_source(p))
        if h in found:
            assets[p] = found[h]
        else:
            missing.append(p)
    if missing:
        die(f'{len(missing)} pictures have no upload on this canvas yet (upload them, then map again):\n  ' + '\n  '.join(missing))
    link = {'canvas': canvas or link.get('canvas'),
            'note': 'Upload ids belong to this one canvas. A new canvas needs `canvas.py prepare` + `map` again.',
            'mapped_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'assets': assets}
    LINK.write_text(json.dumps(link, indent=1, ensure_ascii=False) + '\n')
    print(f'mapped {len(assets)} pictures -> {LINK.relative_to(ROOT)} (canvas: {link["canvas"]})')


def cmd_build(args):
    s, paths = design_paths()
    assets = load_link()['assets']
    missing = [p for p in paths if p not in assets]
    if missing:
        die('these pictures have no canvas upload recorded; run prepare/upload/map first:\n  ' + '\n  '.join(missing))
    for p in sorted(paths, key=len, reverse=True):
        s = s.replace(p, assets[p])
    left = PATH_RE.findall(s)
    if left:
        die(f'public/ paths left after mapping: {left[:5]}')
    if PROJECT.exists():
        shutil.rmtree(PROJECT)
    PROJECT.mkdir(parents=True)
    (PROJECT / ARTBOARD).write_text(s, encoding='utf-8')
    index = {
        'v': 3,
        'createdOnFiles': {'v': 1, 'at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')},
        'title': "Katlin's Bach Weekend",
        'launch': {'view': 'canvas'},
        'pages': [],
        # ONE screen, not the page's full height: sections are 100svh and the artboard is the screen.
        'boards': {ARTBOARD: {'x': 0, 'y': 0, 'w': 1440, 'h': 900, 'title': "Katlin's Bach Weekend",
                              'expand': 'fill', 'is_interactive': True}},
        'order': [ARTBOARD], 'notes': {}, 'designSystems': [],
    }
    (PROJECT / 'canvas.json').write_text(json.dumps(index, indent=1, ensure_ascii=False) + '\n')
    print(f'wrote {PROJECT.relative_to(ROOT)}/canvas.json and {ARTBOARD}')
    print('Publish both onto the canvas: project/canvas.json and project/Main.dc.html (nothing else).')
    print('On a canvas that already has the page, publish only Main.dc.html, after reading the canvas copy first.')


def cmd_pull(args):
    if len(args) != 1:
        die('usage: canvas.py pull <the canvas\'s project/Main.dc.html, downloaded>')
    s = Path(args[0]).read_text(encoding='utf-8')
    by_url = {u: p for p, u in load_link()['assets'].items()}
    for u in sorted(by_url, key=len, reverse=True):
        s = s.replace(u, by_url[u])
    new = sorted(set(BLOB_RE.findall(s)))
    if new:
        die('the canvas page uses pictures uploaded on the canvas that the repo doesn\'t have yet:\n  '
            + '\n  '.join(new) + '\nDownload each (read_asset), save it under assets/ at the path the design should use, '
            'replace its /_blob/ address in the page with public/<that path>, then pull again.')
    if not s.lstrip().lower().startswith('<!doctype html'):
        die('that file doesn\'t look like the canvas page')
    DESIGN.write_text(s, encoding='utf-8')
    print(f'wrote {DESIGN.relative_to(ROOT)}. Next: python3 scripts/build_site.py')


def cmd_status(args):
    link = load_link()
    print('linked canvas:', link.get('canvas'))
    print('pictures mapped:', len(link.get('assets', {})), 'at', link.get('mapped_at'))


if __name__ == '__main__':
    cmds = {'prepare': cmd_prepare, 'map': cmd_map, 'build': cmd_build, 'pull': cmd_pull, 'status': cmd_status}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        die('usage: canvas.py prepare | map FILE.json [--canvas URL] | build | pull FILE.dc.html | status')
    cmds[sys.argv[1]](sys.argv[2:])
