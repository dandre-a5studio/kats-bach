# Working in this repo (instructions for AI agents)

This is Katlin's bachelorette weekend site, live at https://kats-bach.vercel.app. The owner is Drew. He edits visually in a Claude design canvas and isn't a developer: describe changes in terms of what he'll see on the page, in plain language.

## The two copies of the site

- **`design/Kats Cabo Crew - Playground v3.dc.html`**: the design. **This file is the source of truth.** Its pictures are named `public/...`.
- **The root** (`index.html`, `support.js`, `vendor/`, `assets/`, icons): the built website Vercel serves. `index.html` is **generated** from the design by `scripts/build_site.py`. Never hand-edit it.

The working canvas is **"Kats Bach"**: https://claude.ai/code/artifact/733764c8-d9bf-4275-b511-58c8a27434f2 (in Drew's current Claude account; it's linked in `design/canvas-link.json`). The older canvas "Kats Cabo Crew – Playground v3" in his previous account is **retired**: never copy from it, or you'll undo everything since.

Two hard rules:
1. **Never rebuild a canvas from `index.html`**, and never put the design on a canvas by hand. Use `scripts/canvas.py`.
2. **Never copy a canvas page into `design/` by hand.** On a canvas, pictures are canvas uploads (`/_blob/...`) that don't load on the live site. Use `scripts/canvas.py pull`. `build_site.py` and `check_site.py` refuse a design with `/_blob/` in it.

## A. Open the site on a design canvas

**If you can open the linked canvas** (`python3 scripts/canvas.py status` shows it; `read_artifact`/`get_artifact` on it works): it's already loaded. Use it. Before editing, check it matches the repo (see C, step 1).

**Otherwise (a new account, or the canvas is gone): make a new canvas.** One pass, no improvising:
1. `python3 scripts/canvas.py prepare`. It writes the pictures to upload, in batches of 25, to `out/canvas/upload-batches.json`.
2. Create the canvas from the **Design** artifact type, titled "Katlin's Bach Weekend". Don't write anything to it yet.
3. Upload every batch to that canvas: the artifact tool's `upload_asset` with `slug` = the new canvas and `files` = one batch, exactly as written in the JSON.
4. Call `list_assets` on the canvas, save its whole answer with your file tool as `out/canvas/assets.json`, then run
   `python3 scripts/canvas.py map out/canvas/assets.json --canvas <the new canvas's URL>`.
   It matches uploads to pictures by content and refuses if any picture is missing.
5. `python3 scripts/canvas.py build`, then publish exactly `out/canvas/project/canvas.json` and `out/canvas/project/Main.dc.html` to the canvas, as `project/canvas.json` and `project/Main.dc.html`. Publish nothing else: no `public/` folder.
6. Commit `design/canvas-link.json` (the new canvas's link and upload ids) and update the canvas URL in this file and in README.md.

The artboard is 1440×900 on purpose: the page's sections are one screen tall (`100svh`), and on a canvas the artboard *is* the screen. **Never make the artboard the page's full height** (14,000 px makes a 14,000 px hero). To see the whole page, press Play on the artboard and scroll.

## B. Make a change

Edit the canvas's `project/Main.dc.html` (or let Drew edit on the canvas), the way the Design type's instructions say: read the canvas copy first, change only what's asked, publish only that file. Keep the repo in step as you go (C) so the change can be deployed.

A new picture: put the file in `assets/<folder>/<name>`, name it in the design as `public/<folder>/<name>`, upload it to the canvas, re-run `canvas.py map` with the new upload's answer, then `canvas.py build`. `.avif` can't go on a canvas: add a `.webp` copy under `design/canvas-images/` at the same path (`canvas.py prepare` tells you the exact command).

## C. Deploy (canvas → live site)

1. Download the canvas's current `project/Main.dc.html` (`read_file` with `paths`, which saves it as a file) and run
   `python3 scripts/canvas.py pull <that file>`. This writes the design file with `public/` paths. It refuses if the canvas uses a picture the repo doesn't have yet, and tells you how to add it.
2. `python3 scripts/build_site.py`
3. `python3 scripts/check_site.py`. It must say **ready to push**. It checks the build is current, every picture loads, and nothing scrolls sideways at phone (390×844) and desktop (1440×900) widths. Look at `out/check/phone.png` and `out/check/desktop.png`. Web fonts may not load in a sandbox; that's fine.
4. Ask Drew before pushing (pushing publishes). Then commit and push to `main`: `git -c push.negotiate=true push origin main`. Vercel (project `kats-bach`, team *drewandre's projects*) deploys automatically in about a minute. Two projects deploy from this repo; `kats-bach` is the real one (`kats-bach-9zzf` is a duplicate).
5. Confirm with the Vercel tools (`list_deployments`, newest is `READY` with your commit) and open https://kats-bach.vercel.app to check.

## Don'ts

- **Don't create a top-level `public/` folder.** With the "Other" preset Vercel serves it as the whole site and the homepage 404s. Images live in `assets/`; `build_site.py` rewrites `public/` → `assets/`.
- **Don't point `support.js` back at unpkg.com.** The root copy loads React and Babel from `vendor/`; `design/support.js` is the unmodified original.
- **Don't invent design.** The layouts come from the owner's Canva design ("Kat's Bach PDF"). When asked to match it, ask for a screenshot rather than guessing.
- **Don't turn the sticky itinerary scroll on.** It's the `stickyScroll` Tweaks setting, default `false`.
- **Don't rely on `<meta name="theme-color">` for Safari.** Safari 26 ignores it and tints its bars from the page background, which is why `html`/`body` are pink in the design.
