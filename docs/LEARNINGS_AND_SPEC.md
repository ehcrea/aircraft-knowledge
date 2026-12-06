# Ship Knowledge: specification and learnings

Use this as a blueprint for a sister site, such as **Aircraft Knowledge**. It describes how Ship Knowledge is built, the rules its content follows, and what we learned building it. Part 6 maps the setup onto aircraft.

Written 6 December 2026, when the site had 49 vessels, 4 ship-structure pages (3 of them with a 3D model), 23 animated lessons, about 70 glossary terms, a quiz and 4 languages. Commands assume the repository root as the working folder.

---

## 1. What the site is

An interactive, illustrated guide for curious beginners and students: pick a vessel, point at a part, learn its name and what it does, in plain language.

| Feature | What the user gets |
|---|---|
| **Anatomy** | Every vessel drawn four ways (side, top, front, rear) with numbered parts. Hover or tap shows the name; a click pins it in a card with the explanation. ‹ › and the arrow keys step through the parts. Zoom up to 400%. A size comparison (person, bus, football pitch) and a full parts list sit in folds below. |
| **Structure pages** | Drawings of how a ship is built inside: a midship section, a bridge plan, an engine room plan and a cargo hold section. Each has an interactive 3D model next to the 2D drawing. |
| **3D models** | Drag to turn, pinch or Ctrl + wheel to zoom, click to pick a part. "Peel away" removes layers, "Spread apart" pulls the parts away from each other, and every model has a view of its own for phones. |
| **Words to know** | Chips under a part's text pick out glossary words; one click opens the definition in place. |
| **Glossary** | Plain-language terms grouped by topic, each with a button to the drawing where you can see it. |
| **How it works** | Animated SVG lessons in 4 or 5 captioned steps (mooring, docking, stability, locks and so on). They play on their own or can be stepped through. |
| **Quiz** | Name it, find it, which ship, from above, front or rear. Missed questions come back two questions later. There is an easy mode, a streak and a best streak. |
| **Search** | Searches part names, descriptions and the glossary. |
| **Links** | The address follows the state (`#ferry/12`, `#tanker/front/3`, `#hull/3d/5`, `#learn/mooring/3`, `#glossary/ballast`, `#quiz`), so anything can be shared. |
| **Languages** | EN, TR, NL, DE. The language choice is remembered; `?lang=tr` opens a language directly. Words inside the drawings are translated too. |
| **Offline** | A service worker saves everything after one visit. |
| **Search engines** | One static HTML page per language, with the full text, structured data, link previews and a sitemap. |

Tone and rules for the content:
- Plain words.
- Each part's purpose is said in 1 to 3 short sentences.
- Drawings are simplified schematics drawn for the project and not to scale. No copied images.
- Motion stops when the system asks for reduced motion.

---

## 2. Architecture

```
design/project/Main.dc.html   ← the single source: template, data, drawings, logic, translations
        │
        ├─ tools/drawings/*.py, hull3d.js   generate drawings, entries and 3D models INTO the source, between markers
        ├─ tools/i18n/*                     extract English strings, embed translations INTO the source
        │
        └─ tools/build.py  (+ tools/seo_content.mjs, runs the page logic in Node)
                 │
                 ├─ app.js              template + logic + mount (shared by all languages)
                 ├─ index.html, tr/, nl/, de/   static pages: SEO text, JSON-LD, Open Graph, hreflang
                 ├─ sw.js               offline cache, versioned by a hash of app.js
                 └─ sitemap.xml
dc-runtime.js   ← tiny renderer (~6 KB) that runs the design template in any browser
```

- **No framework, no bundler, no npm dependencies.** The build needs only Python 3 and Node.
- **One source file.** `Main.dc.html` is a Claude design-canvas artboard and is very large (about 4 MB). It holds:
  - `<helmet>`: fonts and CSS.
  - The `<x-dc>` template: HTML with `{{path}}` holes, `<sc-if value>` and `<sc-for list as>`.
  - A `<script type="text/x-dc" data-dc-script>` block with the data, the logic, and a `class Component extends DCLogic` whose `renderVals()` returns everything the template binds to.
- **`dc-runtime.js`** rebuilds the tree on each `setState` and patches the live DOM in place, so focus, hover and the text caret survive re-renders. It supports these events: onClick, onMouseEnter, onMouseLeave, onFocus, onBlur, onChange and onInput.
- **The same file is the Claude artifact.** It is published with `publish_files` as `project/Main.dc.html` (slug `87af3e04-2cbe-4b0e-b119-b307e690ed1b`), and is also the source GitHub Pages builds from. Republishing needs the live `base_version`.
- **Hosting:**
  - GitHub Pages, legacy mode, serving `main` from `/`. A push deploys it.
  - Check the deploy with `gh run list -L1 --json status,conclusion,headSha`.
  - `.nojekyll` is in the root.

### Generated-content markers

Scripts write generated content into the source between comment markers. Running a script again replaces its block, so every script can be run any number of times.

| Content | Markers |
|---|---|
| Drawing | `<!--H:id--> … <!--end H:id-->` |
| SHIPS entry | `/*H:id*/, … /*end H:id*/` |
| Glossary block | `/*G:name*/ … /*end G:name*/` |
| Lesson | `/*L:id*/ … ` |
| 3D renderer | `/*H3D*/ … /*end H3D*/` |
| Translations | `/*i18n*/ … /*endi18n*/` |

Rule: **edit the generator, not the generated block.** The exception is the old vessel drawings, which were hand-tuned after they were generated (see `tools/drawings/README.md`).

---

## 3. Content model (the data spec)

### 3.1 Entries: the `SHIPS` array

```js
{ id: 'engineroom',              // URL id, unique, lowercase
  group: 'struct',               // a list section; 'struct' entries are left out of vessel counts and the quiz
  label: "Engine room",          // short name in the list
  title: "Engine room: plan of …",
  kicker: "Ship structure",      // small heading above the title
  intro: "…",                    // 1–3 sentences
  facts: [["Main engine", "Two-stroke diesel, about 10,000 kW"], …],   // "Vessel details" card
  list: ["Main engine", "Turbocharger", …],   // part names; part n = list[n-1]
  spots: [ [n, 3, x, y, w, h, "what it does", [bx, by]], … ],          // hover box + balloon, side view
  views: { top: [...], front: [...], rear: [...] } }                     // optional, same shape per view
```

- **Spot fields:**
  - `n`: the part number.
  - The second field is always `3`.
  - `x, y, w, h`: the hover box, in drawing units.
  - The description.
  - `[bx, by]`: the number balloon.
  - In `views`, a spot may carry an override instead of the description: `{"ch":2,"p":"text"}`, plus a leader-line start point.
- **Drawing canvas:** `viewBox="0 0 1000 340"`, absolutely positioned. Each drawing sits in `<sc-if value="{{is.<id>}}">`.
- **Balloon rules**, checked by every generator's `check()`:
  - Balloons are at least 30 units apart (34 in top views).
  - Each balloon sits inside its own part's box.
  - Parts that are below deck or under water are drawn dashed.
- **Supporting tables:**
  - `KICK`: group headings.
  - `NOUN`: "the ferry …", used in sentences.
  - `LEN`: length, for the size comparison.
  - `FACES`, `FACE_ICON`: the view switch.

### 3.2 Glossary: the `GLOSS` array

```js
{ id: 'sea-chest', cat: 'Engine room', term: 'Sea chest', def: '…', see: ['engineroom', 'side', 18], kw: ['sea chest', 'sea chests'] }
```

- `see` links to a drawing part.
- `kw` lists the words that turn into "Words to know" chips in part descriptions.
- Watch the commas: a generator that appends a block must look at the last *real* entry, with comments stripped, before adding a comma. A stray `,,` makes an empty slot (`undefined`) and breaks the build. This happened once.

### 3.3 Lessons

- `lessonsData()` builds the lesson list (id, CSS class, step time in ms, glossary words, title, steps). `LESSON_N` gives each lesson's number of steps.
- Each lesson is one SVG whose CSS animations are driven by a step class.
- The tools are `lessonkit.py` and `lesson_*.py`. Each script draws one lesson and installs it.

### 3.4 Words inside drawings

An SVG `<text>` is translated only if its exact text is listed in `SVGT`. `localiseSvg()` swaps the text on a language change. Generators add their words to `SVGT` themselves.

---

## 4. 3D models (`tools/drawings/hull3d.js`)

The 3D models use plain WebGL in about 900 lines, with no library. `hull3d.py` inserts the file into the source between the `/*H3D*/` markers.

- **Geometry:**
  - Every model is built from flat polygons: `builder(exOf)` returns `{polys, add}`.
  - `add(pts, o)` takes these options:
    - `n`: the part number (0 for plain structure).
    - `co` / `ci`: the colour of the outer and inner side.
    - `ref`: a point on the inner side.
    - `tag`: the peel level that hides it.
    - `a`: opacity.
    - `cap: true`: a see-through cut face. It is never pickable.
    - `nl: true`: no edge lines.
    - `ex`: how far it moves on "Spread apart".
  - Helpers inside each model: `box`, `face` (a flat decal), `cyl`, `hcyl`, and `run` (a plate along the length between two section points).
- **Units:** models use **the units of their 2D drawing**, so 2D and 3D match:
  - Plans: `W(x, y, h) = [x-500, h, y-170]`.
  - Sections along the ship: `W(x, h, z) = [x-500, h, z]`, with `h = 310 - y`.
- **What a model returns:** `{ polys, anch, tag, maxPeel, home, T, D, fw, fh, sp, narrow }`.
  - `anch`: where each part's number sits, plus how far it moves when spread.
  - `tag`: computed. A part's number hides only when *all* of its non-cap polygons are peeled.
  - `home`, `narrow`: camera yaw and pitch for wide screens and for phones (used when the canvas width / height < 1.25).
  - `fw`, `fh`: the size to fit in view.
  - `sp`: how much to zoom out while spread apart.
- **Rendering:**
  - One vertex buffer per model, a depth buffer, simple lighting, and edge lines.
  - The peel discards fragments in the shader, so peeling never rebuilds buffers.
  - Part numbers and the name tag are drawn on a 2D canvas above the 3D one.
- **Picking:** a number balloon is hit first. Otherwise a ray from the eye picks the nearest polygon, skipping caps and peeled polygons.
- **Page wiring:**
  - `H3D.has(id)`, `H3D.peelMax(id)`, `H3D.sync(state, id, nameOf, pick)`, `zoomBy`, `reset`, and `turnTo(yaw, pitch)` for tests.
  - In the page, a peel-name list and an aria label for each model, and the 2D/3D switch label (Section / Plan / Drawing).
- **The hash** carries `/3d`, for example `#engineroom/3d/10`.
- **To add a model:**
  1. Write `fn()` in `hull3d.js`.
  2. Add it to `MODELS`.
  3. Add its peel names and aria label in `renderVals()`.
  4. Run `python3 tools/drawings/hull3d.py`.

---

## 5. Translations (`tools/i18n/`)

- Every English text is looked up by `hkey(text)`, an FNV-1a hash over UTF-16 code units in base 36. The same function exists in Python (`common.py`) and in the page.
- **If an English text changes, its translations are lost** until they are updated. The page shows English in the meantime. This is safe, but noisy.
- Workflow:

  ```bash
  cd tools/i18n
  python3 extract.py            # writes en.tsv (every English string, grouped by section)
  python3 missing.py            # key | text for each string that has no translation
  # write batch.py with T = {key: (tr, nl, de)}
  python3 add.py batch.py       # appends to tr.tsv, nl.tsv, de.tsv
  python3 embed.py              # copies them into Main.dc.html; must say N/N translated, 0 unused
  cd ../.. && python3 tools/build.py
  ```

- Strings are found by scanning the source for `t('…')` and `tf('…')` literals, plus the data tables (`SHIPS`, `GLOSS`, `SVGT`, `KICK`, `NOUN`).
  - A string built at run time is **not** found.
  - Always write `t('literal')`.
- Delete stale keys from the `.tsv` files when an English text is replaced, so `embed.py` reports 0 unused.
- The translations use standard terms but have not been reviewed by native-speaking specialists. The site says so.

---

## 6. Plan for an aircraft version

### 6.1 Reuse as is
- `dc-runtime.js`, the build and its offline / SEO / sitemap output (change `SITE`, `LOCALE`, the titles and the cache prefix `sk-`; the prefix must differ, see the pitfalls).
- The whole i18n folder.
- The 3D renderer core (`builder`, camera, picking, peel, spread, the phone view).
- The balloon checks, the generator pattern with markers, the quiz and glossary logic, and hash routing.

### 6.2 Rename or adapt
| Ship site | Aircraft site |
|---|---|
| Vessels in groups (cargo, passenger, offshore, small craft) | Aircraft in groups: airliners (narrow-body, wide-body), regional, business jets, cargo freighters, military transport, helicopters, light aircraft, gliders, drones; maybe airships |
| Views: side, top, front, rear | Same four. The top view becomes a plan view and lines up with the side view by x; the front and rear views show the dihedral and engines. |
| Dashed = below deck / under water | Dashed = inside the fuselage or wing (fuel tanks, spars, landing gear stowed) |
| Size comparison: person, bus, football pitch | Same, plus a tennis court or a "737 wingspan" |
| `facts`: length, breadth, draught, deadweight | Length, wingspan, height, MTOW, range, cruise speed, passengers, engines |
| Structure pages: midship section, bridge, engine room, cargo hold | Fuselage cross-section (frames, stringers, skin, floor beams, cargo hold); flight deck panel layout; turbofan cutaway (fan, compressor, combustor, turbine, nozzle); wing box (spars, ribs, fuel tanks, flaps and slats); landing gear; cabin layout |
| 3D models | Fuselage barrel slice, wing box with peel layers (skin, then ribs and spars, then fuel tanks), turbofan with the nacelle cut away and spread apart along the axis, flight deck open-top (like the engine room) |
| Lessons | How a wing makes lift; the four forces; controls (ailerons, elevator, rudder; roll, pitch, yaw); flaps and slats on take-off and landing; how a jet engine works; pressurisation; take-off and landing phases; holding patterns and runways; ILS approach; de-icing; weight and balance |
| Glossary categories | Airframe, Wings and controls, Engines, Systems, Flight deck and navigation, Airport and operations |
| Quiz | Name it, find it, which aircraft, from above, front or rear: unchanged |

### 6.3 Setting up the new repository
1. Copy the structure: `dc-runtime.js`, `tools/build.py`, `tools/seo_content.mjs`, `tools/i18n/`, `tools/drawings/hull3d.js` and `hull3d.py` (rename it, for example to `model3d`), `.nojekyll`, `.claude/launch.json`, `LICENSE`, `icons/`, and `make_icons.py`.
2. Start a new design file with an **empty** `SHIPS` (renamed, for example `CRAFT`), `GLOSS` and lessons, keeping the `Component` class and template. Rename the ship-specific words in the UI.
3. Change the constants in `build.py`: `SITE`, `OG_IMAGE` and the cache prefix. Make a new `og-image.png` and icon.
4. Write one generator script per aircraft or structure page, following `bridge_plan.py`, `engine_room.py` and `cargo_hold.py`. Each script has `PARTS`, `TERMS`, `WORDS`, `entry()`, `check()` and the marker-based installer.
5. Make one complete aircraft first, with all four views, every feature and every language. Then add the others in batches.

---

## 7. Working loop and checks

```bash
python3 tools/drawings/<script>.py                    # writes into the source
python3 tools/drawings/hull3d.py                      # if the 3D models changed
python3 tools/build.py                                # pages, app.js, sw.js, sitemap
node tools/seo_content.mjs design/project/Main.dc.html >/dev/null   # catches syntax errors in the data
python3 -m http.server 8765 --bind 127.0.0.1          # then open http://127.0.0.1:8765/#<id>
```

Before each commit:
- [ ] The generator's `check()` prints nothing: balloons are spaced and inside their parts.
- [ ] `embed.py` reports N/N translated and 0 unused, for all three languages.
- [ ] Desktop: the 2D view, the 3D view, every peel step, spread apart, clicking a part (the hash changes), and Reset view.
- [ ] Phone (375 × 812): the model fits, numbers are readable, and the controls wrap. Check at least one language other than English (TR and DE are the longest).
- [ ] After pushing, the deploy run reports `success`. Then republish the artifact from the live `base_version`.

---

## 8. Learnings

### What worked
- **One source file plus generators with markers.** Content is reproducible, scripts can be run again, and diffs stay readable. The artifact and the live site come from the same file.
- **Plain data tables** (`SHIPS`, `GLOSS`) drive everything: list, cards, search, quiz, glossary links, SEO text and translation extraction.
- **2D and 3D share coordinates.** Parts, numbers and descriptions line up between the drawing and the model with no mapping table.
- **Translation keys made from the text** need no key naming. A missing translation falls back to English instead of breaking.
- **The static SEO page plus the app on top:** search engines and slow phones see real text right away, and the app replaces it when it starts.
- **Reduced motion and the offline service worker** were cheap to add early and hard to retrofit.
- **Checks in code** (`check()` for balloons, `embed.py` counts, `seo_content.mjs` as a syntax check) caught most mistakes before the browser did.

### Pitfalls we hit, with their fixes
| Problem | Fix |
|---|---|
| A closed 3D model (bridge with its roof, a closed hold) hides the parts people want to see | Open by default: the engine room has no deck; the cargo hold opens with its covers rolled back and the near side cut away. Use peel steps to open more. Pick a camera looking down (pitch about 1.0 rad) and keep walls no taller than the machines. |
| Part numbers are drawn on top of everything, so a number for a part at the back can sit over a part at the front | Accepted; turning the model or opening a peel step makes it clear. A future fix is to dim numbers whose anchor is hidden behind something (depth-test the anchor). |
| A glossary block appended after a block that already ended in a comma made `,,` (an empty slot), and the build crashed on `None` | Strip comments before checking for a trailing comma (now done in the generators). |
| The local preview showed an old build | The service worker served the cached page. Unregister it and clear the caches (or use a cache-busting query) while testing. |
| A phone view picked while the canvas was still wide | The narrow view is chosen when the model opens. After resizing, press Reset view. |
| Balloons crowded on busy drawings | `check()` in every generator, and `nudge.js` to suggest moves; use leader lines in top views. |
| Re-running old drawing scripts overwrote hand fixes | Mark such scripts as stale in the README, and keep hand fixes in JSON (`viewfix.json`, `topfix.json`) that the scripts apply. |
| Two sites on the same GitHub Pages origin (`ehcrea.github.io`) share browser cache storage, and the service worker deletes every cache with its prefix except its own | Give each site its own cache prefix: `sk-` for ships, `ak-` for aircraft (in `build.py`'s service worker). Otherwise one site wipes the other's offline copy. |
| The scratch translation helper lived outside the repository | Now `tools/i18n/add.py` and `missing.py`. |
| The README drifted (it still says 39 vessels and 8 lessons) | Regenerate the counts in the README from the data in `build.py`, or check them before each release. |

### Design and writing rules worth keeping
- Explain **what a part does and why**, not just what it is: "The slope makes the cargo slide to the middle, under the hatch, where the grabs can reach it."
- Every new part gets a number, a hover box, a balloon, a description, and at least one glossary link where it makes sense.
- Use the same names in the list, the 2D drawing, the 3D tag and the glossary.
- Every new feature works in all four languages, on a phone, by keyboard, and with reduced motion before it ships.
- Use original schematic drawings with no copied art, and add a disclaimer on the About page. Do the same for aircraft: no airline liveries or manufacturer logos. Use generic names, or real type names only as text facts.
