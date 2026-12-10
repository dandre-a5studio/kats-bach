# Katlin's Bach Weekend

Static site, no build step. Deploy on Vercel with Framework Preset "Other" (no build command, output directory = root).

- `index.html` — the page (exported from the "Kats Cabo Crew – Playground v3" design)
- `support.js` — the small runtime the page needs
- `vendor/` — React 18.3.1 and Babel 7.29.0 (MIT, see THIRD-PARTY-NOTICES.txt)
- `assets/` — photos and drawings (not named `public/`: Vercel would serve only that folder)
