# Working in this repo (instructions for AI agents)

Read `README.md` first. It explains the two versions of this site. These are the rules that matter most.

## The one thing to get right

This repo holds **two things**:

- **`design/`**: the editable design source (a Claude design `.dc.html` page). **This is the source of truth.**
- **Everything at the root** (`index.html`, `support.js`, `vendor/`, `assets/`): the **built website** that Vercel serves. `index.html` is **generated** by `scripts/build_site.py`.

Changes flow design → website only. Never hand-edit `index.html`, and never rebuild a design canvas from it. The original design page is "Kats Cabo Crew – Playground v3", https://claude.ai/artifact/B6NKYemggEtNDAwod3dpqX, and it's private to Drew's account. If you can't open it, ask the user to share it with your account. Failing that, run `python3 scripts/make_canvas_project.py` and publish `out/canvas/project/` onto a canvas.

## Making a change

1. Edit the design, on the design page if you have it, otherwise `design/Kats Cabo Crew - Playground v3.dc.html`.
2. If you edited on the design page, copy its `.dc.html` (and `support.js` if it changed) into `design/`. Put new images in `assets/`, at the path the design uses under `public/`.
3. Run `python3 scripts/build_site.py`. It must succeed. It lists any image the design uses that's missing from `assets/`.
4. Check the page in a browser at desktop width (~1440×900) **and** phone width (~390×844) before pushing. Serve the repo root (`python3 -m http.server`) and open `index.html`.
5. Commit and push to `main`. Vercel (project `kats-bach`, team *drewandre's projects*) deploys it automatically. There's no build step on Vercel.

If you changed the design file in the repo directly, tell the user, so the same change gets made on the design page. Otherwise their next copy will overwrite it.

## Don'ts

- **Don't create a top-level `public/` folder.** With the "Other" preset, Vercel serves it as the whole site and the homepage 404s. Images live in `assets/`, and `build_site.py` rewrites the design's `public/` paths.
- **Don't set a canvas artboard to the page's full height.** Sections use `min-height: 100svh`, and the artboard counts as the screen, so a 14,000 px artboard makes a 14,000 px hero. Use about 1440×900.
- **Don't point `support.js` back at unpkg.com.** The root copy loads React and Babel from `vendor/`; `design/support.js` is the unmodified original.
- **Don't invent design.** The layouts come from the owner's Canva design ("Kat's Bach PDF"). When asked to match it, ask for a screenshot of the Canva page rather than guessing. Past guesses were the main source of rework.
- **Don't turn the sticky itinerary scroll on.** It's the `stickyScroll` Tweaks setting, default `false`.

## Audience

The site's owner and editor is not a developer. Describe changes in terms of what she'll see on the page, in plain language.
