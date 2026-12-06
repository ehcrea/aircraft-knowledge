# Ship Knowledge — Interactive Guide

An interactive guide to ships, boats and offshore units.

**Live page:** https://ehcrea.github.io/ship-knowledge/

## What's inside

- **Ship anatomy:** 39 vessels, each drawn four ways (side, top, front and rear) with numbered parts. The top view lines up with the side view, and parts below deck or under water are shown dashed. Switch with the Side / Top / Front / Rear buttons, or swipe past either end of the drawing on a phone. They are grouped as:
  - Ships: multi-purpose ship, container ship, car & passenger ferry, chemical tanker, anchor handling tug supplier, fishing vessel.
  - Cargo ships: bulk carrier (with a midship cross-section of its ballast tanks), crude oil tanker, LNG carrier, reefer, ro-ro carrier, heavy-lift ship, cattle ship, car carrier, LPG carrier.
  - Passenger ships: cruise ship, sailing yacht, fast ferry.
  - Service and navy vessels: tug, icebreaker, trailing suction hopper dredger, cable-laying ship, frigate, submarine, cutter suction dredger, aircraft carrier, research vessel.
  - Offshore units: jack-up rig, drill ship, semi-submersible, crane vessel, FPSO, pipelay vessel, wind turbine installation vessel.
  - Small craft: pilot boat, rescue lifeboat, motor yacht, harbour fireboat, push boat.

  Pick a ship from the list on the left (on a phone, from the "Choose a ship" button); the « button hides the list to give the drawing more room. Hover over a part (or tap it on a phone) to see its name and what it does. Click it to pin it in the card below the drawing, then step through the parts with the ‹ › buttons or the left and right arrow keys. Next to it, "Vessel details" gives the main figures. To look closer, pinch the drawing on a phone or trackpad, or use the − / + buttons (up to 400%); a new ship or view starts at 100% again. Two folds under the cards open a size comparison with a person, a city bus and a football pitch, and the full parts list; clicking a part there shows it on the drawing. Propellers, radars, flags, sails and water jets move gently; in the top views the cranes slew, radars turn, navigation and helideck lights glow and blink, and the waves and wake drift; in the front and rear views the clouds drift, funnels smoke, crane hooks sway and the navigation lights glow. The motion stops when the system asks for reduced motion.
- **Words to know:** under a selected part, chips pick out the maritime words in its description. Clicking one opens its definition right in the card, with a link to the full glossary.
- **Glossary:** 34 maritime terms in plain language (bow and stern, port and starboard, draught, ballast, bulkhead and more), grouped by topic. Where a word can be seen on a drawing, a button takes you there.
- **Quiz:** four kinds of question, alone or mixed:
  - "Name it": pick the name of the highlighted part.
  - "Find it": click the named part on the drawing.
  - "Which ship?": name the vessel from its silhouette.
  - "From above": name the vessel from its top view.
  - "Front or rear?": say which end of the ship you are looking at.

  A question you miss comes back two questions later, marked "Second try", until you get it right; the score card shows how many are waiting. Easy mode gives two answers to choose from instead of four. The score keeps your streak and best streak. Quiz one vessel or all of them.
- **How it works:** eight animated lessons, each in steps with a caption: mooring lines (head, stern, spring and breast lines), docking with a tug and bow thruster, navigation lights and the rules for meeting, crossing and overtaking, propulsion and steering (engine, shaft, propeller, thrust, rudder), anchoring, and cargo and ballast (loading and deballasting, sagging and hogging, the load line), stability (G, B, the metacentre and the righting lever), and how a jack-up drilling rig works (towed out, legs down, preload and jack up, drilling from the cantilever). They play on their own, or step through them with the buttons or the arrow keys. With reduced motion switched on in the system, each step shows its end state.
- **Search:** across all part names and descriptions, and the glossary.
- **About:** what the site is, the author (E. Tozlu · ehcrea.com), links to ehcrea.studio on Instagram and Facebook, the other tools at tools.ehcrea.com, the license and the source on GitHub, and a disclaimer.
- **Languages:** English, Turkish, Dutch and German, switched with the EN / TR / NL / DE buttons at the top. The choice is remembered; `?lang=tr` in the address opens a language directly. The words in the drawings and the flags on the ships follow the language.
- **Links:** the address follows what you look at, so any ship, view and part can be shared. Examples:
  - `#ferry/12`: the ferry, side view, part 12.
  - `#tanker/front/3`: the chemical tanker, front view, part 3.
  - `#quiz`: start the quiz.
  - `#glossary/ballast`: the glossary, at "ballast".
  - `#learn/mooring/3`: the mooring lesson, step 3 (also `docking`, `lights`, `propulsion`, `anchoring`, `cargo`, `stability`).
  - `#about`: the About page.

  The "Copy link to this part" button copies the current one.

## Files

| Path | What it is |
|---|---|
| `index.html`, `tr/`, `nl/`, `de/` | The web pages served by GitHub Pages, one per language, with the page text as plain HTML for search engines (generated, do not edit by hand) |
| `app.js` | The drawings and page logic shared by those pages (generated) |
| `sitemap.xml` | The four pages for search engines (generated) |
| `sw.js` | Service worker: after one visit the whole guide, fonts included, works without a connection. Pages are fetched fresh when online (after 3 s it falls back to the saved copy); a new build replaces the saved copy (generated) |
| `dc-runtime.js` | Small renderer that runs the design template in any browser |
| `design/project/Main.dc.html` | The source design (Claude design-canvas artboard): markup, drawings and data |
| `design/project/canvas.json` | Canvas index for the design |
| `tools/build.py` | Builds the pages, `app.js` and `sitemap.xml` from the design file (needs Node) |
| `tools/seo_content.mjs` | Reads the ships, lessons and glossary out of the design file in each language, for `build.py` |
| `tools/drawings/` | Scripts that generate the ship drawings in the design file; see its README |
| `tools/i18n/` | Translations (`tr.tsv`, `nl.tsv`, `de.tsv`) and the scripts that extract, list (`missing.py`), add (`add.py`) and embed them |
| `docs/LEARNINGS_AND_SPEC.md` | How the site is built, its content rules, what we learned, and a plan for a sister site (aircraft) |
| `icons/` | Favicon and app icons (`icon.svg` is the source), and `og-image.png`, the picture shown in link previews |
| `tools/make_icons.py` | Renders the PNG and ICO icons from `icons/icon.svg` (needs `pymupdf` and `pillow`) |
| `site.webmanifest` | App name, colours and icons for "Add to Home Screen" |

## Editing

Edit `design/project/Main.dc.html`, then rebuild and preview:

```bash
python3 tools/build.py
python3 -m http.server 8765
```

Open http://127.0.0.1:8765 to check it, then commit and push. GitHub Pages republishes automatically.

### Translations

Every English text in the page is looked up in the translation files by a short code made from the text itself. If you change an English text, its translations no longer match and the page shows English there until they are updated:

```bash
cd tools/i18n
python3 extract.py
```

This lists every English text with its code in `en.tsv`. Add or fix the lines with the same code in `tr.tsv`, `nl.tsv` and `de.tsv` (code, a tab, the translation), then:

```bash
python3 embed.py
```

It reports how many texts each language has and which are missing, and copies the translations into the design file. Then rebuild with `python3 tools/build.py`.

## Notes

The ship drawings are simplified schematics drawn for this project, not to scale. The "what it does" descriptions are written in plain language for this project. The Turkish, Dutch and German translations use standard maritime terms but have not yet been reviewed by a native-speaking mariner; corrections are welcome in the `.tsv` files.

## License

[MIT](LICENSE) © 2026 E. Tozlu ([ehcrea](https://ehcrea.com)).
