# Aircraft Knowledge — Interactive Guide (starting point)

A sister site to [Ship Knowledge](https://ship.ehcrea.com/): aircraft drawn four ways with numbered parts,
structure pages with 3D models, animated lessons, a glossary, a quiz, four languages, offline use.

**Read first:** [docs/LEARNINGS_AND_SPEC.md](docs/LEARNINGS_AND_SPEC.md) — how the ship site is built, its content rules,
its learnings, and the plan for this site (part 6).

## What is here

| Path | What it is |
|---|---|
| `dc-runtime.js` | The small renderer for the design template (unchanged from the ship site) |
| `tools/build.py` | Builds the pages, `app.js`, `sw.js`, `sitemap.xml` and `robots.txt` from `design/project/Main.dc.html`. `SITE` is set to `https://aircraft.ehcrea.com/` and the offline cache prefix to `ak-` |
| `tools/make_og.py` | Draws the picture shown when a link is shared, one per language (`icons/og-image*.png`), with Google Chrome. Run it again after a change to the page titles or the narrow-body side view |
| `tools/seo_content.mjs` | Reads the entries, lessons and glossary out of the design file for `build.py` |
| `tools/i18n/` | Translation scripts: `extract.py`, `missing.py`, `add.py`, `embed.py` with the `tr`, `nl` and `de` tables |
| `tools/models/model3d.js`, `model3d.py` | The WebGL 3D renderer and the 3D models: the aircraft (`narrowbody`, `widebody`, `turboprop`, `jumbo`, `regionaljet`, `bizjet`, `freighter`, `fighter`, `hurkus`, `gokbey`, `anka`, `tb2`, `akinci`, `trainer`, `glider`, `floatplane`, `waterbomber`, `helicopter`, `airlifter`, `tiltrotor`), each a short spec in the units of its side view built by `aircraft()`, and the structure pages (`wbsection`, `wbcockpit`), built with `kit()` in the units of their drawing, so part numbers match the drawings. Run `python3 tools/models/model3d.py` after a change |
| `tools/drawings/narrowbody.py`, `widebody.py`, `turboprop.py`, `jumbo.py`, `regionaljet.py`, `trainer.py`, `helicopter.py`, `airlifter.py`, `glider.py`, `bizjet.py`, `waterbomber.py`, `floatplane.py`, `hurkus.py`, `gokbey.py`, `uav.py`, `freighter.py`, `fighter.py`, `tiltrotor.py` | The aircraft: side, top, front and rear drawings, numbered parts, facts and glossary terms, written into the design file between `H:key` markers. `narrowbody.py` holds the shared drawing helpers and colours; the others reuse its part texts word for word where a part is the same, so they share the translation. `helicopter.py` holds the `install()` that `airlifter.py` and `glider.py` reuse, and `bizjet.py` holds the shared `hc_entry()` and `run()` that the later ones use; `freighter.py` draws on `jumbo.py`'s wing, engines and top view. `uav.py` makes three drones (ANKA, TB2, AKINCI) from one table of measurements each, places their balloons, and writes the same table into `model3d.js`, so run `model3d.py` after it. Run the script (it checks the balloons first), then translate and rebuild |
| `tools/drawings/generations.py` | The two radar pictures in the "4th and 5th generation" section on the fighter page (run after `fighter.py`, whose KAAN shape it uses) |
| `tools/drawings/wbsection.py`, `wbcockpit.py` | Structure pages, like the ship site's cargo hold: a slice through a wide-body's fuselage and an airliner's flight deck, each one drawing with numbered parts, facts and glossary terms, and a 3D model in `model3d.js`. `wbsection.py` holds the shared `check()` and `install()`; run it before `wbcockpit.py`, then translate and rebuild |
| `tools/drawings/lessonkit.py`, `lesson_*.py` | The How it works lessons: how a wing makes lift (`lift`), the four forces (`forces`), pitch, roll and yaw (`axes`), flaps, slats and spoilers (`flaps`), reading the instruments (`instruments`), landing gear and brakes (`gear`), from gate to gate (`phases`), finding the way (`nav`), inside a jet engine (`engines`), pressurisation (`press`), ice, rain and lightning (`weather`), how a helicopter flies (`heli`), how a glider stays up (`glider`) and how a seaplane leaves the water (`seaplane`), faster than sound (`sonic`), air traffic control (`atc`), how a propeller works (`prop`), red tags, pins and covers (`tags`), runway signs, lights and markings (`signs`), backup systems (`backup`), new energy for flight (`energy`), how a drone flies (`drone`), flying without a pilot on board (`autonomy`) and air taxis (`airtaxi`). Each script writes its drawing, CSS, steps, labels and glossary terms into the design file between `/*L:id*/` markers; `lessonkit.py` keeps them in order. Run the script, then translate and rebuild |
| `tools/drawings/examples/` | Ship generator scripts to copy from: `cargo_hold.py`, `engine_room.py`, `bridge_plan.py` (one page with parts, glossary terms and drawing words), `lessonkit.py`, `topkit.py`, `endkit.py` |
| `tools/drawings/balloons.js`, `nudge.js` | Balloon spacing check and suggested moves |
| `reference/ship-Main.dc.html` | The whole ship design file: template, CSS, logic and data. The starting point for `design/project/Main.dc.html` |
| `reference/ship-README.md`, `ship-drawings-README.md` | The ship site's READMEs |
| `site.webmanifest` | App name, colours and icons for "Add to Home Screen" |
| `icons/icon.svg`, `icons/favicon.svg` | The app icon (an airliner seen from the front) and a bolder version for browser tabs. After changing either, run `tools/make_icons.py` (needs `pymupdf` and `pillow`) to render `favicon.ico`, `apple-touch-icon.png`, `icon-192.png` and `icon-512.png`. `ship-icon.svg` is the ship site's icon, kept for reference |
| `.claude/launch.json` | Local preview server on port 8766 |

## Pictures on the home page, in the lists and in the glossary

There are no image files for these. `craftArt()`, `lessonArt()` and `closeUp()` in the page logic cut them from the drawings
already in the template, so they follow every change to a drawing. A new aircraft needs its place in the side view added to `BOX`
and its length to `LEN`; a new lesson needs its best step in `LESSON_PIC` and its place in `LESSON_GROUPS`. A lesson with a `now` list gets the dated "Where are we now?" box. `PART_LESSON` says
which lesson step explains a part.

All drawings are original schematics. Reference books such as the PDF in this folder are for reading only:
nothing is traced or copied from them, and `.gitignore` keeps them out of the repository.

## License

Code: [MIT](LICENSE). Drawings, text, translations, pictures and 3D models:
[CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/),
© 2026 E. Tozlu ([ehcrea](https://ehcrea.com)). You may share the content
unchanged and non-commercially, with credit. Printed or paid use needs
permission. [LICENSE](LICENSE) lists which parts are which.
