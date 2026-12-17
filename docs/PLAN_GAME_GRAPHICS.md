# Plan: Let's fly! graphics, weather and wind

Written on 2026-12-17, after the quick graphics pass shipped in PR #26 (sky gradient, sky and ground light, grass
and runway pattern, plane-shaped shadow, puffy clouds, varied trees, propeller disc).

## Goal and limits

Make the game look like a good small flight sim: one detailed valley with its airfield, real weather and time of
day, a detailed trainer, and smooth frame rates on phones and computers. Keep what the site promises:

- **No scores** and nothing saved between visits; settings last for the visit only, like "Pilot style".
- **Small and quick to open:** no image, model or sound files to download. Everything is built in code when the game
  starts. `fly.js` is about 64 KB today; the target is 200–300 KB at the end, still a small part of `app.js`.
- **Our own renderer**, no 3D library (three.js would add about 600 KB for things the game mostly has).
- **Original:** an original trainer and airfield, no real airline, maker or place.
- **Teaching first:** weather and wind should show what the lessons explain (crosswind, headwind, gusts, visibility),
  with exercises for them.

What is out of reach, and why (say so in the About text if asked): Microsoft Flight Simulator streams the whole
planet from satellite and 3D city data, hundreds of gigabytes, and runs as an installed program on strong graphics
cards. A web page that opens in seconds on a phone cannot do that.

## Where the game is today

- `tools/game/fly.js` (installed into `design/project/Main.dc.html` between `/*fly*/` markers by
  `tools/game/fly.py`). WebGL 1, one main shader program plus a small sky program.
- The world is one static mesh: an 8 × 8 km hill grid around the field, a far plain, a grass runway, hangar,
  windsock, 260 trees and 26 clouds. Fog fades to the sky's haze at about 2.6 km.
- The plane is the parts viewer's trainer (`H3D.geometry('trainer')`), with five hinged parts moved in the vertex
  shader. Shadow: the plane squashed flat onto the ground, drawn once per pixel with the stencil.
- Quality today: the drawing resolution steps down when frames are slow; outlines and the ground pattern switch off at
  the lowest step.
- The physics (`FLY.sim`) has no wind. Eight exercises; `tools/tests/fly.test.mjs` has 50 checks.

## The parts

### 1. Renderer groundwork: WebGL 2 and quality levels

- Ask for a WebGL 2 context first, fall back to WebGL 1 with today's look (Low only). WebGL 2 is in all current
  browsers (Safari since 15); it gives multisampled render targets, depth textures for shadow maps, instancing,
  float textures and 3D textures for the clouds.
- Draw into an off-screen buffer at the chosen resolution, then one final pass: tone mapping (so a bright sky and a
  dark cockpit both look right), a touch of sun glare and colour grading by time of day.
- **Quality: Auto, Low, Medium, High** (a new button next to "Change the view", for the visit only).
  - Auto starts at Medium on phones and High on computers, then watches the frame time: if the smoothed frame time
    stays above 20 ms for two seconds it steps down one level, and after ten seconds well under 12 ms it may step up
    once. It never flickers between two levels (a step back up is allowed only once per visit).
  - What each level turns on is listed in the table under "Quality levels" below.
- Instanced drawing for trees, grass tufts and runway lights, so thousands of them cost one draw call each.
- Frame-rate target: 60 fps on Low on a mid-range phone, 60 fps on High on a recent laptop. A small debug read-out
  (frame time and level) behind `?flydebug` in the address (for example `/?flydebug#fly`), not shown otherwise. Done in session 1 (2026-12-17).

### 2. Weather and wind (the teaching part)

- **Weather presets** (a "Weather" button, for the visit): Clear, Few clouds, Scattered, Broken, Overcast, Rain,
  Low cloud and mist. Each sets the cloud cover and base, visibility, light and wind. A "Custom" panel lets the user
  set cloud cover, cloud base, visibility, wind direction and speed, and gusts.
- **Clouds**
  - High: real 3D clouds, ray-marched through a small noise texture generated at start (a 64³ or 96³ 3D texture),
    lit by the sun with soft shading and silver edges. They are drawn at half resolution and blended in, so they cost
    about the same at any screen size. Flying into a cloud fades the view to white.
  - Medium and Low: soft cloud puffs as camera-facing sprites (billboards), shaded with the same light, with no
    sharp edges. Low uses fewer of them.
  - Overcast: a cloud deck with a textured base seen from below, and a flat bright sea of cloud seen from above.
- **Rain**
  - Rain streaks around the camera (instanced lines that move with the wind), denser in heavy rain.
  - In the cockpit view: drops on the windscreen that run back with the airspeed, drawn on the HUD canvas layer.
  - A wet runway: darker grass and a soft sky reflection on the apron and hangar roof (screen-space on High, a
    simple sky-colour sheen on Medium and Low).
  - A darker sky, less sunlight, and shorter visibility (the fog distance comes from the visibility setting).
  - Sound: rain noise mixed into the existing engine sound, only when Sound is on.
- **Wind in the physics** (in `FLY.sim`, so the tests cover it)
  - A steady wind (direction and speed) with height: weaker near the ground (a simple power law,
    V(h) = V₁₀ (h ÷ 10 m)^0.15, capped above 300 m).
  - Gusts: a smooth random variation (filtered noise), and on High a little turbulence near the ground in strong
    wind. The plane flies through the air mass: airspeed, angle of attack and lift come from the velocity relative
    to the air, and the ground speed differs from the airspeed.
  - The instruments: the speed already shown is airspeed; add ground speed to the strip, and the windsock and the
    "what is happening" line react to the wind ("Wind from the left: point the nose a little into it").
  - Checks in `fly.test.mjs`: no wind gives today's results exactly; a 10 kt headwind shortens the take-off roll as
    expected; in a steady crosswind the heading differs from the track by the wind correction angle from
    `PHYS.wind` (the same formula as the Go deeper navigation panel).
- **New exercises** (the exercise list grows from 8 to 11)
  1. **Crosswind take-off and landing:** keep the plane on the runway centre line in a 10 kt crosswind. Links to the
     navigation lesson, "Heading and track".
  2. **Headwind and tailwind:** fly the same circuit with a headwind and a tailwind and see the ground speed change.
     Links to the navigation panel's wind triangle.
  3. **Low visibility:** find the runway in mist with a 3 km visibility, using the heading and a 3° glide path.
     Links to the ILS step.

### 3. Sun and time of day

- A time-of-day setting (Dawn, Morning, Noon, Afternoon, Dusk, Night), for the visit. The sun's direction comes from
  the time; the default stays the current afternoon light, so nothing changes unless the user picks.
- A physically based sky (a simple single-scattering model with Rayleigh and Mie terms, computed in the shader):
  blue at noon, warm at sunrise and sunset, dark blue at night with stars.
- The fog, the ambient light and the cloud lighting all take their colour from the same sky model, so everything
  matches at every time of day.
- Night: runway edge lights (instanced points with a soft glow), lights on the hangar apron, the plane's navigation
  lights (red left, green right, white tail) and a flashing beacon, and the landing light lighting the runway in
  front of the plane on approach.

### 4. A detailed trainer, made for the game

- A new model, `trainerHD`, built in code like the parts viewer's models but with much more detail: a rounded
  fuselage with a proper cowling and spinner, wing struts with fairings, wheel fairings, a curved windscreen and side
  windows you can see through (into the cabin), a three-blade or two-blade propeller with a proper blur disc,
  antennas, step and door outlines, and panel and rivet lines.
- Its shape follows the parts viewer's trainer (same size and proportions, same centre of gravity and hinge lines),
  so the physics and the tests stay valid; the control-surface test in `fly.test.mjs` runs against the new model.
- Paint: an original white and orange scheme with the site's colours, no registration of a real country, no maker's
  logo. Panel lines and a soft paint shine come from a small texture drawn in code at start (a canvas, about
  512 × 512), not a downloaded image.
- Materials: a simple physically based shading (base colour, metal or paint roughness) with a reflection of the sky
  model, so the plane picks up warm light at dusk and dulls in rain.
- **Cockpit:** a real 3D cockpit for the cockpit view: panel with working round instruments (airspeed, attitude,
  altimeter, vertical speed, heading, turn coordinator) drawn into a small canvas texture each frame, a yoke that
  moves with the controls, throttle and flap lever, seats, door frames and the wing root above. The current 2D
  frame on the HUD canvas stays as the Low version.
- The parts viewer keeps its own, simpler trainer; nothing in the anatomy section changes.

### 5. Shadows, scenery and water

- **Shadow maps** (Medium and High): a cascaded shadow map for the sun (two cascades on Medium, three on High), so
  the plane shades itself (the wing's shadow on the fuselage) and the hangar and trees cast shadows. Low keeps
  today's flattened-plane shadow.
- **Terrain:** a larger area (about 20 × 20 km) in tiles with levels of detail, so the hills near the plane have
  more triangles than far ones. Field patterns, hedgerows along field edges, and a soft colour change with height.
- **Scenery** (all original and generic): a small village with houses and a church tower, two roads, a river and a
  lake, a second small airfield about 15 km away to fly to, and power lines on one side of the valley (a hazard to
  look out for, without making it dramatic).
- **Water:** the lake and river reflect the sky and clouds and ripple in the wind (a simple normal-map ripple
  generated in code), with a darker colour in rain.
- **Grass near the runway:** instanced grass tufts that sway with the wind on High, so the wind is visible.
- **Antialiasing:** multisampling (MSAA) on the off-screen buffer on Medium and High.

### Quality levels

| Feature | Low | Medium | High |
|---|---|---|---|
| Resolution scale | 0.75–1 | 1–1.5 | up to the screen's |
| Clouds | few puffs | billboard puffs | 3D ray-marched |
| Rain | streaks | streaks + wet ground | + windscreen drops, reflections |
| Plane | today's model | detailed model | detailed model + reflections |
| Shadows | flattened plane | shadow map, 2 cascades | 3 cascades, softer edges |
| Trees and grass | trees | trees | trees + grass tufts |
| Antialiasing | browser's own | MSAA 2× | MSAA 4× |
| Ground pattern, outlines | off | on | on |

## Sessions (ship after each)

| # | Contents | Why first |
|---|---|---|
| 1 | WebGL 2 with WebGL 1 fallback, off-screen buffer and final pass, quality levels with Auto, instancing, debug read-out | Every later part depends on it; on its own it changes little in the picture |
| 2 | Wind and gusts in the physics, the weather presets with billboard clouds, rain streaks, visibility, ground speed on the strip, the three new exercises, tests | The teaching part, and it works on every level |
| 3 | Time of day and the sky model, night lights, 3D clouds on High, windscreen drops, wet ground | Builds on the weather and the final pass |
| 4 | The detailed trainer and its paint, materials, prop blur | The biggest single piece of modelling |
| 5 | The 3D cockpit with working instruments | Needs the new model |
| 6 | Shadow maps, larger terrain with levels of detail, village, roads, lake and river, second airfield, grass tufts | Scenery last, once the performance budget is known |
| 7 (if needed) | Tuning on real phones, translations of the new words (TR, NL, DE), the About text | Polishing |

What was built (all seven sessions shipped by 2026-12-17), where it differs from the plan above: shadows are the
buildings and trees flattened along the sun's rays through the stencil (buildings on Medium, trees too on High), not
shadow maps; clouds stay soft puffs with a fade when you fly into them, not ray-marched 3D clouds; there are no power
lines. Session 7 added the About paragraph on the lessons and the game, stops drawing while the game is scrolled out
of view, and keeps tree shadows to High.

Each session adds its new words to `tools/i18n` (about 40–80 strings a session, mostly in sessions 2 and 5).
Turkish terms checked in the DHMİ dictionary on 2026-12-17: crosswind "Yan Rüzgâr", visibility "Görüş", wind shear
"Rüzgâr Kesmesi". DHMİ has no entry for gust or cloud base: use "ani rüzgâr (hamle)" and "bulut tabanı", the usual
meteorology words, and keep them the same everywhere.

## Checks each session

- `node tools/tests/fly.test.mjs`: all existing checks still pass (no wind must give the same flight as today), plus
  the new ones for that session.
- In the preview: each camera view on desktop and on a 375 px phone, each quality level, each new setting; no
  WebGL errors (`gl.getError()`) and no console errors; screenshots before and after from the same camera positions.
- A frame-time read-out on the preview machine at each level. The hidden preview pane slows the game, so the real
  frame rate must be checked on a phone and a laptop by the user (or with the pane in front) before shipping each
  session; say clearly when it was not.
- The WebGL 1 fallback still draws today's game (test by forcing it with `?flywebgl1` in the address).
- Reduced motion: no screen shake from gusts, rain falls more gently, and no flashing beacon.

## Open choices for the user

1. Order: start with session 1 (groundwork), or go straight to session 2 (wind and weather) on WebGL 1 and move to
   WebGL 2 afterwards? Recommended: session 1 first; it is short and makes the rest cheaper.
2. Should the weather and time-of-day settings be offered as presets only, or also as the "Custom" panel?
3. The detailed trainer's paint: white and orange in the site's colours, or another original scheme?
4. Should the second airfield be part of this plan, or left for later?
