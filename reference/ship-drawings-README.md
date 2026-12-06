# Drawing scripts

The ship drawings in `design/project/Main.dc.html` are generated SVG. These scripts build them.

`tools/drawings/run.sh` is stale: the drawings have since been edited by hand, and rerunning it rewrites existing ships. Run single scripts instead; `animate.py`, `trucks.py` and `ships2.py` are safe to rerun.

| File | What it does |
| --- | --- |
| `cargo.py`, `offshore.py`, `detail.py`, `other.py`, `boats.py`, `new.py` | Drawing helpers: hulls, houses, cranes, machinery, lifeboats |
| `endkit.py` | Builder for front and rear views |
| `more.py`, `putmore.py` | The added vessels and small craft |
| `ships2.py` | Ten more vessels (PSV, minehunter, coaster, tall ship, DSV, seismic vessel, CTV, ERRV, split hopper barge, floating dock), all four views; `check` tests balloons, `preview` writes `out/ships2.html`, `install` puts them in the page and in `animate.py` |
| `endviews.py`, `endall.py`, `putviews.py` | Front and rear views (`viewfix.json` holds hand fixes) |
| `topkit.py` | Builder for top views: hull outlines, deckhouses, hatches, cranes; dashed for parts below deck or under water |
| `sidespots.js`, `topviews.py`, `puttop.py` | Top views: x positions come from the side view, so the two line up (`topfix.json` holds balloon moves; balloons closer than 34 units move onto the water with a leader line) |
| `setdot.py`, `dots-more.json` | Balloon positions |
| `animate.py` | Classes and CSS for the moving parts |
| `jackup_lesson.py` | How it works: the jack-up rig lesson (drawing and CSS) |
| `lessonkit.py`, `lesson_*.py` | How it works lessons: each script draws one lesson and installs it (`lesson_shipbuild`, `lesson_hogsag`, `lesson_materials` and `lesson_corrosion` are the hull structure lessons) |
| `hull_section.py` | Ship structure: the midship cross-section of a bulk carrier (drawing, entry and its 19 parts) |
| `hull3d.js`, `hull3d.py` | The 3D models, drawn with WebGL (drag to turn, pinch to zoom, tap to pick, peel away layers, spread apart): `hull()` is the midship section in the 2D section's units, `bulk()` the whole bulk carrier in metres, lofted from its midship section, `bridge()` the ship's bridge in the units of its 2D plan, `engineroom()` the engine room, open at the top, in the units of its 2D plan, `cargohold()` one hold of the bulk carrier with its near side cut away, in the units of its 2D section. Ships with a model are the keys of `MODELS`; `hull3d.py` puts `hull3d.js` into the page's script |
| `bridge_plan.py` | Ship structure: plan of a typical integrated bridge (drawing, entry and its 22 parts: navigation, alarms and communications), the 8 glossary terms of Bridge and navigation, and the drawing's words in `SVGT` |
| `engine_room.py` | Ship structure: plan of a cargo ship's engine room (drawing, entry and its 21 parts: main engine, shaft line, generators, pumps, purifiers, boiler, control room), the 5 glossary terms of Engine room, and the drawing's words in `SVGT` |
| `cargo_hold.py` | Ship structure: one cargo hold of a bulk carrier cut along its length (drawing, entry and its 16 parts: hatch covers, coaming, stools, corrugated bulkheads, tanks, ladder, bilge well), 4 glossary terms of Hull and structure, and the drawing's words in `SVGT` |
| `gloss_structure.py` | The 18 glossary terms of Hull and structure |
| `trucks.py` | Ferry vehicle deck |
| `balloons.js` | Checks that number balloons are at least 30 units apart |
| `nudge.js` | Suggests balloon moves for any that are too close |
| `sea.py` | One-off: sea and waterline pass (already applied) |

Generated JSON goes to `out/`, which is not committed.
