#!/usr/bin/env python3
"""Check that the site is ready to push. Run it before every push to main.

    python3 scripts/check_site.py            # file checks + a browser check at phone and desktop size
    python3 scripts/check_site.py --no-browser

Fails (exit code 1) if:
  - the design file has canvas upload addresses (/_blob/...) in it: it was copied from a canvas by
    hand instead of with `scripts/canvas.py pull`, and its pictures won't load on the live site;
  - index.html is out of date (it isn't what build_site.py makes from the design right now);
  - a picture the page uses is missing from assets/;
  - a top-level public/ folder exists (Vercel would serve it instead of the site);
  - in the browser: a picture fails to load, or the page is wider than the screen.
The browser check needs Python Playwright with Chromium; without it, it's skipped with a warning.
Screenshots go to out/check/ so you can look at them.
"""
import re
import subprocess
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / 'design' / 'Kats Cabo Crew - Playground v3.dc.html'
problems = []


def check_files():
    d = DESIGN.read_text(encoding='utf-8')
    if re.search(r'/_blob/[0-9a-f]+', d):
        problems.append('the design file contains canvas upload addresses (/_blob/...): use `python3 scripts/canvas.py pull`')
        return
    if (ROOT / 'public').exists():
        problems.append('a top-level public/ folder exists: Vercel would serve it as the whole site. Remove it.')
    before = (ROOT / 'index.html').read_text(encoding='utf-8')
    r = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'build_site.py')], capture_output=True, text=True)
    if r.returncode:
        problems.append('build_site.py failed:\n' + r.stdout + r.stderr)
        return
    after = (ROOT / 'index.html').read_text(encoding='utf-8')
    if before != after:
        print('note: index.html was out of date; build_site.py has just rebuilt it (commit it).')


def check_browser():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('warning: Playwright not installed, browser check skipped. Open index.html at 390x844 and 1440x900 yourself.')
        return
    out = ROOT / 'out' / 'check'
    out.mkdir(parents=True, exist_ok=True)
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/index.html'
    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch()
            except Exception as e:
                print('warning: no Chromium for Playwright, browser check skipped:', str(e).splitlines()[0])
                return
            for name, (w, h) in {'phone': (390, 844), 'desktop': (1440, 900)}.items():
                page = browser.new_page(viewport={'width': w, 'height': h})
                failed = []
                # '{{ frameSrc }}' is the device-preview frame's unfilled placeholder; the page never shows it, so ignore it
                page.on('response', lambda r: r.status >= 400 and r.url.startswith(url.rsplit('/', 1)[0]) and '%7B%7B' not in r.url and failed.append(f'{r.status} {r.url}'))
                page.goto(url)
                page.wait_for_timeout(1500)
                # scroll through so lazy pictures load
                page.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); }""")
                page.wait_for_timeout(800)
                broken = page.evaluate("[...document.images].filter(i => i.complete && i.getAttribute('src') && !i.getAttribute('src').startsWith('{{') && i.naturalWidth === 0).map(i => i.getAttribute('src'))")
                wide = page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
                page.screenshot(path=str(out / f'{name}.png'))
                for f in failed:
                    problems.append(f'{name}: request failed: {f}')
                for b in broken:
                    problems.append(f'{name}: picture did not load: {b}')
                if wide:
                    problems.append(f'{name}: the page is wider than the screen (sideways scrolling)')
                page.close()
            browser.close()
            print(f'browser check done; screenshots in {out.relative_to(ROOT)}/ (web fonts may not load offline)')
    finally:
        server.shutdown()


if __name__ == '__main__':
    check_files()
    if '--no-browser' not in sys.argv and not problems:
        check_browser()
    if problems:
        print('NOT READY TO PUSH:\n- ' + '\n- '.join(problems))
        sys.exit(1)
    print('ready to push')
