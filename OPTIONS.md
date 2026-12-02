# Crew Chief app: the three options (Dec 1, 2026)

Live app (main) is rolled back to the Dec 1 Bristol data build. It has the Bristol data and the crash fix, and no new home row or sector map.

1. **Freeze.** No pushes to the live app without Brandon's yes. Changes get shown in a preview first.
2. **Roll back.** Done. main equals commit 28af0be. Nothing was deleted.
3. **Clean rebuild.** Not started. Rewrite the page code from scratch, keeping the look and data.json.

## Where everything is

- Home quick-access row, Bristol sector map, coach file fix: branch `home-blend-2026-12-01` (commit 446f066).
- Bristol five-sector map data only: commit 65ea844, also on that branch.
- Personal Best Sim redesign (Nov 29): branch `pb-redesign`.
- ChatGPT preview and Bristol overlay pack: crew-chief-hq, branch `chatgpt/bristol-app-handoff`.

## Known issue on the live app

The home page shows COTA coaching text (T1, esses, 6A) under the Bristol hero. A duplicate coachCard function causes it. The fix is on `home-blend-2026-12-01`.
