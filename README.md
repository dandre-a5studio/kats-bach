# Katlin's Bach Weekend

The trip website for Katlin's bachelorette weekend in Cabo San Lucas, January 14–17, 2027.

**Live site:** https://kats-bach.vercel.app

---

## There are two versions of this site. Know which one you're editing.

| | **The design** | **The website** |
|---|---|---|
| What it is | The editable page, in Claude's design editor | The published copy that guests see |
| Where it lives | Claude design page "Kats Cabo Crew – Playground v3" in Drew's Claude account: https://claude.ai/artifact/B6NKYemggEtNDAwod3dpqX (private to that account). A copy of its source is in this repo under `design/`. | This repo: `index.html`, `support.js`, `vendor/`, `assets/`, icons |
| Who edits it | Anyone, visually, in the design editor | Nobody by hand. It's **generated** from the design. |
| Source of truth? | **Yes** | No |

Changes flow one way: **design → website**. The website is built from the design. It can't be turned back into a design, so don't try to rebuild a canvas from `index.html`. If you need the design and can't open the original page, use `design/` (see "No access to the original design page" below).

---

## How to change the site

1. **Edit the design.** Open Playground v3 and make the change there.
2. **Copy the design source into this repo.** Download or copy the page `Kats Cabo Crew - Playground v3.dc.html` (and `support.js` if it changed) into `design/`, replacing the old copy. Add any new images to `assets/`, at the same path the design uses under `public/` (for example, the design's `public/wear/fiesta-1.jpeg` goes in `assets/wear/fiesta-1.jpeg`).
3. **Build the website:**
   ```sh
   python3 scripts/build_site.py
   ```
   This rewrites `index.html`. It fails with a list if the design uses an image that isn't in `assets/`.
4. **Commit and push to `main`.** Vercel deploys automatically within about a minute.

To only fix a typo, you can edit `design/Kats Cabo Crew - Playground v3.dc.html` directly and run step 3. Do the same edit on the design page too, or the next copy from it will undo your fix.

---

## How it's deployed

- **Host:** Vercel, project **`kats-bach`** in the team *drewandre's projects*, linked to this repo's `main` branch.
- **Every push to `main` goes live.** Other branches get preview URLs.
- **No build step on Vercel.** Framework preset is "Other", with no build command, and the output directory is the repo root. Vercel serves the files as they are, so `index.html` must already be built (step 3 above) before you push.
- **Python 3 is only needed on your machine,** to run the build script. There are no dependencies.

---

## What's in this repo

| Path | What it is |
|---|---|
| `index.html` | **Generated.** The website page. Don't edit by hand; run `scripts/build_site.py`. |
| `support.js` | The small runtime that draws the page. It's the design's `support.js` with its three `unpkg.com` links pointed at `vendor/`. |
| `vendor/` | React 18.3.1 and Babel 7.29.0, bundled so the site doesn't depend on a CDN. Licenses are in `vendor/THIRD-PARTY-NOTICES.txt`. |
| `assets/` | All photos and drawings: crew, villa, rooms, outfit mood boards, palms, and the Sunday photo. |
| `favicon.ico`, `favicon-32.png`, `apple-touch-icon.png` | Browser tab and home-screen icon: a palm tree in the site's colors. |
| `og-image.jpg` | The preview image shown when the link is shared (1200×630, the hero). |
| `design/` | **The design source:** a copy of the Playground v3 page, its `support.js`, and `compat.json`. This is what you edit and build from. |
| `scripts/build_site.py` | Design → website. Adds the title, icon and share tags, and rewrites `public/` → `assets/`. |
| `scripts/make_canvas_project.py` | Repo → an editable design project folder. See the next section. |
| `CLAUDE.md` | Instructions for AI agents working in this repo. |

---

## No access to the original design page (for example, from another Claude account)

The design page is private to the account that made it. To work on the design from somewhere else, either:

- **Share it.** Open the design page in Drew's account and share it with the other account. This is the best option: you keep editing the real thing.
- **Recreate it from the repo:**
  ```sh
  python3 scripts/make_canvas_project.py      # writes out/canvas/project/
  ```
  This puts the design page, `support.js`, `compat.json` and every image (as `public/`) in the layout a Claude design canvas expects. Publish those files onto a new canvas.

---

## Gotchas

- **Never add a top-level `public/` folder.** With the "Other" preset, Vercel serves `public/` *as the entire site*, which hides `index.html` and gives a 404 on the homepage. That's why the website keeps images in `assets/`, even though the design calls the folder `public/`. The build script handles the rename.
- **Sections are sized "one screen tall"** (`min-height: 100svh`): the hero, the rooms, and each itinerary and What to Wear page. In a browser that means one screen. On a design canvas the artboard *is* the screen, so an artboard set to the whole page's height (for example 14,000 px) stretches every one of those sections to that height. Give the artboard a normal screen height (about 900 px) and let the page scroll.
- **Sticky itinerary scroll is a switch, and it's off.** The design has a Tweaks setting, `stickyScroll` (default `false`). When it's on, the itinerary pins to the screen and swipes from day to day; when it's off, the days stack and scroll normally. Leave it off unless asked.
- **Fonts:** the headings use Luxurious Script and Over the Rainbow, and body text uses Gilda Display, all from Google Fonts. The PDF's body font, "The Seasons", is a paid font that can't be used on the web; Gilda Display stands in for it.
- **The site is public.** Anyone with the link sees the photos and the villa address. Vercel can add a password (Settings → Deployment Protection) if that changes.
