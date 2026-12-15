# COTA National Course · Crew Chief handoff

Open `COTA_3D_Viewer.html` in a modern browser. Press **Play** and switch between **3D replay** and **2D map**. Both views use the same playhead, racing lines and sector jumps. **Follow car** shows the grade from behind either Gen 4 marker. Drag the model to orbit or use the Overhead, Turn 1, 6A–6B, Observation Tower and Pit Straight presets.

| File | Contents |
| --- | --- |
| `COTA_3D_Viewer.html` | Self-contained replay and viewer. WebGL with a 2D fallback |
| `COTA_National_3D.glb` | Venue model with named meshes for pavement, runoff, curbs, pits and landmarks |
| `COTA_Elevation_Relief.glb` | Standalone raised ribbon inspired by the supplied relief reference, using National Course geometry |
| `COTA_Replay_Geometry.json` | 1,537 equally stationed rows with shared center, edges, map coordinates, sectors and elevation anchors |
| `COTA_Registered_Replay.json` | My Line and Target Line from the Crew Chief preview |
| `COTA_National_2D.svg` | Matching top-down atlas and turn numbers |
| `Gen4_Car_Marker.glb` and `Gen4_Car_Marker.svg` | Original generic, unbadged 3D car and matching 2D marker |
| `COTA_Model_Preview.jpg` | Overview and three rendered camera angles |
| `PROMPT_FOR_CLAUDE_OR_GROKBOT.md` | Copy-ready implementation brief |

## Replay coordinate contract

- The track ID is `COTA` and the layout is the 2025–26 Cup National Course. Public course length is 2.4 miles. The atlas centerline uses a 3,849.55 m station basis. That distance and track/curb widths are visual approximations.
- `s` is normalized distance starting at the start/finish line and increasing in driving direction. `lane` is 0 at the driver's left edge and 1 at the driver's right edge. `s = 1` wraps onto the finish line.
- Interpolate across the surrounding rows on the station grid. Each `surfaceEdges` row is [left x, left y, left z, right x, right y, right z]. Each `edges` row is [left SVG x, left SVG y, right SVG x, right SVG y]. Use the same lateral fraction in both coordinate systems.
- The JSON world is local right-handed Z-up, in meters, with the start/finish center and elevation at zero. The GLB is right-handed Y-up. Transform world [x, y, z] to GLB [x, z, -y]. The Gen 4 mesh points along GLB +X. Pitch and yaw follow the tangent to the lane. Visual crossfall is flat.
- A replay contains unique roles `mine`, `preferred` (the Target Line) and optional `pro`. Each role has monotonically advancing samples of `{s, lane}`, or `{s, lane, t, mph?}` for timed data. Elapsed seconds must be nonnegative and increase within a timed line. Same-station holds are allowed with elapsed times. At most 8,000 samples per role.
- `window.crewChiefReplay.setReplay(payload)` loads a replay. `setView('2d'|'3d')` swaps views without changing the playhead. `seek(fraction)` advances the current playback mode on a normalized 0–1 scale. These APIs are in the viewer document, so a same-origin iframe host can access them through its contentWindow.
- Distance compares the lines at the same station. Lap time compares their elapsed clocks, which can put the cars at different stations. The example clocks integrate video-derived speed estimates along the atlas and display ≈. A registered line is a visual guide whose offsets were fitted into the model's paved corridor. It cannot establish a cut or penalty. No full-lap Pro series or new brake/throttle data was inferred.

## Layout and sector gates

| Sector | Scope | Start station, approx. |
| --- | --- | --- |
| S1 | Start/finish through Turn 1 exit | 0 m |
| S2 | Turns 2–6, including the esses | 470 m |
| S3 | Turns 6A–6B, including the new connector | 1,241 m |
| S4 | Back straight and Turn 12 braking/exit | 1,600 m |
| S5 | Stadium, Turns 13–15 | 1,965 m |
| S6 | Carousel, Turns 16–18 | 2,470 m |
| S7 | Turns 19–20 and finish | 3,020 m |

The gates register the existing Crew Chief comparison sectors to this map. They are approximate and independent of the venue’s timing loops. The course order is 1–6, 6A, 6B, 12–20. The 6A corner turns sharply left onto the link. 6B turns left to join the existing back straight. The Grand Prix section from Turns 7–11 is outside this race route.

## Research and model decisions

| Feature | How it was modeled | Evidence |
| --- | --- | --- |
| Turn 1 grade | Start/finish is zero. Turn 1 crests at +40.5384 m / 133 ft. The rest of the elevation is a smooth estimated profile through the downhill exit, esses, connector, stadium and final turns. | [Official course map](https://www.nascaratcota.com/documents/cota-turns.pdf) · [Promoter’s Turn 1 elevation figure](https://www.nascaratcota.com/news/numbers-nascar-circuit-americas.html) |
| 6A–6B | Tight left, short connector with a wall, second left to the back straight. Shared COTA atlas XY used for continuity. | [2025 Cup route explanation](https://www.motorsport.com/nascar-cup/news/cota-nascar-layout-changes-shortcut-turn-6/10699688/) |
| Painted runoff and ripple strips | Red/white/blue bands through the esses and around the carousel, plus separate curb and runoff meshes. Short-course widths and paint edges are visually reconstructed. | Supplied aerial and venue map · [Race promoter’s paint summary](https://www.nascaratcota.com/news/numbers-nascar-circuit-americas.html) |
| Turtles and tire packs | Gold pieces mark historically documented turtle zones at Turns 4–6. Tire packs represent event features at T6/6A and T19. Individual dimensions and placements are illustrative. | [Promoter’s 2021 infrastructure summary](https://www.nascaratcota.com/news/numbers-nascar-circuit-americas.html) · [2026 tire pack update](https://www.nascar.com/news-media/2026/02/24/hauler-talk-turn-6-changes-unveiled-for-circuit-of-the-americas/) |
| Tower and amphitheater | A 251-foot class tower, elevated deck, red structural tubes and adjacent open seating bowl inside the carousel. The front straight includes garages, pit road, pit lane markings, pit wall and main grandstand. Massing is simplified from the references. | [Tower architect](https://www.mirorivera.com/observation-tower) · [Venue tower overview](https://circuitoftheamericas.com/blog/2024/2/20/all-about-the-cota-tower/) · supplied aerial and 3D map |
| Relief view | Neutral top and dark vertical sides from the uploaded relief example, with the same National Course geometry and elevation data as the viewer. | Supplied relief reference |

The models use generic architecture and car paint with no logos or sponsor graphics. Survey or photogrammetry data would be needed before using this terrain for driving physics. Replay and shader tests were run outside the live Hub.

The compact starter’s flag stand sits at start/finish on the pit-wall side of the control line. Its enclosure and dimensions are visual approximations. Use a small starter’s stand at start/finish on future Crew Chief track diagrams and models, following track references for the side and style. The SVG symbol marks its position.
