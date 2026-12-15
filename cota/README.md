# COTA National Course assets (preview)

Source: COTA National Crew Chief handoff (HANDOFF.md in this folder has the coordinate contract).

- `COTA_Replay_Geometry.json`: shared station grid for 2D and 3D. `s` runs 0..1 from start/finish, `lane` 0 is the driver's left edge, 1 is the right edge.
- `COTA_Registered_Replay.json`: the built in My Line and Target Line. Evidence is `estimated`. The clocks come from video speed estimates, so the app shows them with an approx sign.
- `COTA_National_3D.glb` (11 MB, loaded only when the driver taps 3D) and `Gen4_Car_Marker.glb`: unbranded venue and car models.
- `../vendor/cota3d.js`: three.js plus the 3D view, built from the handoff scene code. Loaded on first tap of 3D.

## How lines are stored and identified

Each line is its own entry with an id, a role, a source and an evidence label. Nothing is merged.

| id | meaning |
| --- | --- |
| `mine`, `preferred` | Built in My Line and Target Line. Never replaced or edited by an import |
| `import<N>:pro` | A Pro Line loaded from a file. Partial coverage is allowed. The car and line show only where the file has data |
| `import<N>:preferred` | A proposed new Preferred Line. Shown in gold as "Proposed Line (file name)" beside the Target Line, never in place of it |
| `import<N>:mine` | An imported My Line, shown as "Imported My Line (file name)" |

Comparison rule: the Target Line is always the built in `preferred`. A proposed line is compared by toggling it on next to the Target Line. Gap readouts only ever use built in `mine` and `preferred`.

Load a file from Fix > Full track > COTA > "Load a replay". Files must pass the contract: unique roles, `s` rising within 0..1, elapsed `t` rising, at most 8000 samples per role. A bad file is refused with the reason and nothing changes.
