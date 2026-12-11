#!/usr/bin/env python3
"""Assemble an editable design project folder from this repo.

    python3 scripts/make_canvas_project.py [out-dir]     # default: out/canvas

Produces out/canvas/project/ laid out the way a Claude design canvas expects:
    project/compat.json
    project/Kats Cabo Crew - Playground v3.dc.html
    project/support.js
    project/public/...     (copied from assets/; the design refers to public/)

Use this when the original design page (see CLAUDE.md) isn't reachable, e.g.
from another Claude account: publish these files onto a canvas, or upload them.
Do NOT rebuild a canvas from the root index.html; that is the built website.
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'out' / 'canvas'
proj = out / 'project'
if proj.exists():
    shutil.rmtree(proj)
proj.mkdir(parents=True)
for f in ['compat.json', 'Kats Cabo Crew - Playground v3.dc.html', 'support.js']:
    shutil.copy2(ROOT / 'design' / f, proj / f)
shutil.copytree(ROOT / 'assets', proj / 'public')
print(f'wrote {proj}')
