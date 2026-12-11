# Katlin's Bach Weekend

The trip website for Katlin's bachelorette weekend in Cabo San Lucas, January 14–17, 2027.

**Live site:** https://kats-bach.vercel.app
**Design canvas:** "Kats Bach", https://claude.ai/code/artifact/733764c8-d9bf-4275-b511-58c8a27434f2 (private to Drew's current Claude account)

---

## How it fits together

| | **The design** | **The website** |
|---|---|---|
| What it is | The page as you edit it, on a Claude design canvas | The published copy guests see |
| In this repo | `design/Kats Cabo Crew - Playground v3.dc.html` | `index.html`, `support.js`, `vendor/`, `assets/`, icons |
| Edited by | You, on the canvas (or Claude, on your behalf) | Nobody by hand. It's **built** from the design. |
| Source of truth? | **Yes** | No |

Changes flow one way: **canvas → design file → website**. Three scripts do every step, so nothing is done by hand:

| Script | What it does |
|---|---|
| `scripts/canvas.py` | Puts the design on a canvas (`prepare`, `map`, `build`) and brings it back (`pull`). |
| `scripts/build_site.py` | Builds `index.html` from the design file. |
| `scripts/check_site.py` | Checks the site is ready to push: up to date, every picture loads, nothing scrolls sideways on a phone. |

The older canvas "Kats Cabo Crew – Playground v3" (in Drew's previous Claude account) is **retired**. Don't copy from it.

## Asking Claude to work on it

From any Claude account, attach this repo and say what you want. `CLAUDE.md` tells Claude exactly how to:

- **open the site on a canvas**: the linked canvas if this account can open it, otherwise a new one, set up in one pass with all its photos;
- **make changes** on the canvas;
- **deploy**: bring the canvas back into the repo, build, check, and push to `main`. Claude asks before pushing.

Why a new canvas takes a few steps: on a canvas, every photo has to be uploaded to that canvas, and uploads belong to one canvas in one account. `canvas.py` lists what to upload, matches the uploads to the photos by their content, and writes the page with the right addresses. `design/canvas-link.json` records which canvas the repo is linked to and its upload ids.

## Deploying

- **Host:** Vercel, project **`kats-bach`** in *drewandre's projects*, linked to this repo's `main` branch. (`kats-bach-9zzf` is a duplicate project on the same repo and can be deleted.)
- **Every push to `main` goes live** within about a minute. Other branches get preview URLs.
- **No build step on Vercel** (preset "Other", output = repo root), so `index.html` must be built before pushing. `check_site.py` catches a stale one.
- Only Python 3 is needed to build. The browser check in `check_site.py` uses Playwright if it's installed.

## What's in this repo

| Path | What it is |
|---|---|
| `index.html` | **Generated.** The website page. Don't edit by hand. |
| `support.js` | The runtime that draws the page: the design's `support.js` with its three unpkg.com links pointed at `vendor/`. |
| `vendor/` | React 18.3.1 and Babel 7.29.0, so the site doesn't depend on a CDN. Licenses in `vendor/THIRD-PARTY-NOTICES.txt`. |
| `assets/` | All photos and drawings. The design calls this folder `public/`. |
| `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png`, `og-image.jpg` | Tab icon, home-screen icon and link-preview image. |
| `design/…v3.dc.html` | **The design**, with `public/` photo paths. |
| `design/canvas-link.json` | The linked canvas and its photo upload ids. |
| `design/canvas-images/` | `.webp` copies of the villa photos, for canvases (they refuse `.avif`). |
| `design/support.js`, `design/compat.json` | The design's original runtime and export record. |
| `scripts/` | `canvas.py`, `build_site.py`, `check_site.py` (above). |
| `CLAUDE.md` | Step-by-step instructions for Claude. |

## Gotchas

- **Never add a top-level `public/` folder.** Vercel would serve it as the entire site and the homepage would 404.
- **Sections are one screen tall** (`100svh`). On a canvas the artboard *is* the screen, so the artboard stays 1440×900; press Play on it to scroll the whole page.
- **Safari's pink bars** come from the page background (pink), not `theme-color`: Safari 26 ignores that tag.
- **Sticky itinerary scroll** is a Tweaks switch (`stickyScroll`), off. Leave it off unless asked.
- **Fonts:** Luxurious Script, Over the Rainbow and Gilda Display, from Google Fonts. Gilda Display stands in for the PDF's paid font, "The Seasons".
- **The site is public.** Anyone with the link sees the photos and the villa address. Vercel can add a password (Settings → Deployment Protection).
