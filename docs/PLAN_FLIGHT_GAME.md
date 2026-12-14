# Plan: "Let's fly!", a 3D flying game with the trainer

Written on 2026-12-11 for the week of 2026-12-14, and updated the same day with the user's answers. Nothing is built
yet. **Order:** this game first, then Go deeper batch 2 (`docs/PLAN_GO_DEEPER.md`, "Batch 2 in detail").

## The user's decisions (2026-12-11)

1. **3D**, not a side view.
2. The section is called **"Let's fly!"**.
3. **No scores, no stars, no timers.** The game is for learning what the plane can do and how it moves.
4. **Raising and lowering the nose (pitch) must be in it.** In 3D the plane also rolls and yaws, so all three axes
   from the "Pitch, roll and yaw" lesson are covered.
5. Game first, then batch 2.

## The idea

You sit behind a small two-seat propeller trainer on a grass airfield, in the site's own clean 3D style. You can taxi,
take off, climb, turn, stall, recover, lower the flaps and land, at your own pace. Short guided exercises explain each
move as you try it and link to the lesson that explains it. Nothing is scored; the only feedback is what the plane
does and a calm line saying why.

It is an original game: the plane is the site's own trainer model, with no logos or livery, and no real aircraft type
is named. There is no damage or crash drama: touching the ground too hard just stops the plane, says what happened and
offers "Try again".

## Where it sits on the site

- A new top-level section **Let's fly!** after Quiz (`view: 'fly'`, hash `#fly`). Translations to check: TR "Haydi
  uçalım!", NL "Laten we vliegen!", DE "Los, wir fliegen!". Check the menu still fits on a phone (it already scrolls
  sideways).
- The trainer's anatomy page and its 3D view get a **"Fly it"** button.
- The lessons "How a wing makes lift", "Pitch, roll and yaw", "Flaps, slats and spoilers" and "The four forces" get a
  small "Try it in Let's fly!" link that opens the matching exercise.

## 3D: how it is drawn

The anatomy 3D viewer (`tools/models/model3d.js`, `H3D`) is an orbit viewer built around one model. The game needs a
world and a moving camera, so it gets **its own small WebGL renderer** in `tools/game/fly.js`, reusing what can be
reused:

- **The plane:** expose the trainer's built geometry from `H3D` (for example `H3D.geometry('trainer')`, giving the
  vertex array and the propeller "turn" groups). The game draws it with a simpler shader in the same colours and
  light, with the propeller spinning by throttle and the control surfaces (elevator, ailerons, rudder, flaps) moving
  visibly. Moving surfaces need hinge data: add a hinge axis and a part id for each surface in the trainer spec.
- **The world:** a flat airfield with one grass runway, a windsock, a hangar and a few trees (simple shapes), on a
  gently rolling landscape (a coarse height map, a few km across) that fades into the sky with distance fog. A sky
  gradient and a few flat clouds. No textures needed; flat colours in the site's palette.
- **Shadow:** the plane's blob shadow on the ground (a soft dark disc), which also helps judge height on landing.
- **Cameras:** a chase camera behind the plane (default), a cockpit view with a simple panel, and a free "look around"
  camera by dragging (or the mouse) while paused. Switch with C or a button.
- **Speed:** aim for 60 fps on a mid-range phone; drop the shadow and the landscape detail on slow devices. Pause when
  the tab is hidden or the section is left. `prefers-reduced-motion`: no camera shake, gentler camera follow.

Spike first (session 1): confirm that the trainer geometry can be taken out of `H3D` and drawn by a second renderer
without breaking the anatomy viewer, and that the app's update loop leaves a canvas alone while the game runs.

## The plane and its physics

A rigid body with six degrees of freedom, stepped at a fixed 120 Hz; simplified, but true to the lessons.

- **Typical two-seat trainer, given as "about" values:** mass about 750 kg, wing area about 15 m², span about 10 m,
  engine about 80 kW (about 110 hp) with a fixed-pitch propeller. Check these against the anatomy page's facts for the
  trainer so the two agree.
- **Lift and stall:** L = ½ ρ V² S C_L with C_L rising with the angle of attack up to about 15°, then dropping (the
  stall). Flaps raise C_{L,max} and add drag. Aim for a stall speed of about 48 kt clean and about 42 kt with full
  flaps, typical of trainers.
- **Drag:** C_D = C_{D0} + C_L² ÷ (π e AR), plus flap and wheel drag. Glide ratio about 9 with the engine off.
- **Thrust:** T = η P ÷ V, capped at a static thrust of about 2.5 kN.
- **Pitch:** the elevator makes a pitching moment; the tail gives natural stability, so with the stick let go the nose
  settles back.
- **Roll:** the ailerons make a roll rate; damping stops it when they are centred. A banked plane turns, and the lift
  that leans over means it must pull a little to keep its height (the "Making a turn" step of the axes lesson). Slight
  spiral tendency, as in real planes, but slow.
- **Yaw:** the rudder yaws the nose; adverse yaw from the ailerons is gentle. An **auto-rudder** option (on by default,
  and always on for touch) keeps turns coordinated so beginners don't need the rudder.
- **Propeller effects:** none (no torque or P-factor), to keep it simple; mention in a note that real ones have them.
- **Ground:** wheels with rolling friction, brakes and nosewheel steering by rudder. Rotate for take-off at about
  55 kt. A touchdown with a sink rate over about 3 m/s, a wing touching, or leaving the field stops the plane with a
  message.
- **Air:** the ISA density from `PHYS.rho` (Go deeper batch 1). Calm air by default; an optional steady wind (from the
  windsock's side) for the landing exercise later.
- **Boundaries:** if the plane flies too far, a gentle message turns it back towards the field (no invisible wall).

### Node test (`tools/tests/fly.test.mjs`)

- Trimmed level flight at 90 kt with a sensible throttle, and it stays level for 60 s hands off.
- The stall speed from the game's numbers matches V_S = √(2W ÷ (ρ S C_{L,max})) within a knot, clean and with flaps.
- Take-off roll at full throttle about 250–350 m; best climb rate about 3–4 m/s (600–800 ft/min).
- Engine off, glide ratio about 9.
- A 30° bank level turn at 90 kt gives a load factor of about 1.15 and a radius and rate matching
  R = V² ÷ (g tan φ) within 5 %. (This ties to batch 2's turn calculator.)
- Same results at 30, 60 and 144 frames per second (the fixed step works).

## Controls

| Move | Keyboard | Touch |
|---|---|---|
| **Nose up / nose down (pitch)** | ↑ / ↓ or W / S | Left stick: drag up / down |
| Roll left / right | ← / → or A / D | Left stick: drag left / right |
| Yaw left / right (rudder; steer on the ground) | Q / E or Z / X | Two small rudder buttons (optional; auto-rudder is on) |
| Throttle | Shift / Ctrl, or + / − (and 0–9 for steps) | A vertical throttle slider on the right |
| Flaps (up, take-off, landing) | F (down a step), G (up a step) | Flaps button with three steps |
| Brakes | B (hold) | Brakes button (hold) |
| Camera | C | Camera button |
| Pause and help | P or Esc | Pause button |

- Up arrow means **nose up** by default. A setting "Pilot style: pull back for nose up" swaps it (↓ = nose up), kept
  for the visit only.
- A gamepad works too, if one is connected (left stick, triggers for throttle). Optional; only if cheap.
- The game only takes keys while it has focus, so the page's own shortcuts and screen readers aren't disturbed. Every
  on-screen control is a real labelled button or slider, at least 44 px across.
- The left stick is a ring that appears under the thumb; on a phone the game asks to be turned sideways (landscape).

## On the screen

- **Instruments** (a strip at the bottom, readable on a phone): airspeed (kt and km/h), height above the field (ft and
  m), vertical speed, heading, bank angle, throttle, flaps, and an **angle of attack gauge** with a red zone near the
  stall. Optional: a small artificial horizon.
- **"What is happening" line:** one calm sentence about the state, for example "Climbing: the extra thrust carries the
  plane up", "Banked 30°: the plane turns; pull a little to keep the height", "Stall: lower the nose to get the air
  flowing over the wing again".
- **Stall warning:** the word "Stall" and a flashing border (not colour alone). Sound is **off by default**; a sound
  button gives an engine hum and a stall horn.
- An `aria-live` region updated a few times a minute at most, and full text for every message. The canvas has a text
  description.

## Exercises instead of scores

Each exercise sets the plane up, shows two or three short steps with a tick as each is done, and ends with "What you
learned" and a link to the lesson. Ticks last for the visit only; there are no scores, stars or timers. Any exercise
can be left for free flight at any time.

1. **Taxi and take-off:** steer on the ground, full throttle, raise the nose at about 55 kt, climb away.
2. **Nose up, nose down (pitch):** climb and descend, and see the speed trade with height; level off at 300 m.
   Links to "The four forces" (climbing, descending).
3. **Roll and turn:** bank 30° and turn to a heading, pull a little to keep the height, then roll level. Links to
   "Pitch, roll and yaw".
4. **The rudder (yaw):** switch auto-rudder off, see adverse yaw, fix it with the rudder.
5. **Slow flight and the stall:** slow down, watch the angle of attack gauge, stall, and recover by lowering the
   nose. Links to "How a wing makes lift", step 5.
6. **Flaps:** fly slowly with and without flaps and compare the stall speed. Links to "Flaps, slats and spoilers" and
   its Go deeper calculator.
7. **Approach and landing:** start on final at 150 m, flaps down, about 65 kt, touch down gently.
8. **Engine off:** the engine stops at 600 m; glide back to the field at the best glide speed.

Free flight is always there, starting on the runway.

## How it is built

- `tools/game/fly.js`: the game (physics, renderer, input, exercises), one IIFE exposing `FLY` (`mount(canvas)`,
  `unmount()`, `pause()`, `state()`, `exercise(id)`), much like `H3D`. `tools/game/fly.py` writes it into
  `Main.dc.html` between `/*fly*/` markers, like `tools/models/model3d.py`. Rebuild with
  `node tools/seo_content.mjs design/project/Main.dc.html >/dev/null && python3 tools/build.py`.
- `model3d.js` gains a way to hand out the trainer's geometry and hinge data; the anatomy viewer must stay as it is
  (check every 3D model still draws).
- The app: the section, menu entry and hash route; the canvas, instruments and touch controls in the template; the
  exercise texts; the "Fly it" and "Try it in Let's fly!" links.
- All text through `t()`, then the usual i18n steps (`extract.py`, `missing.py`, a batch file, `add.py`, `embed.py`).
  About 120 new strings. Check Turkish terms with the DHMİ dictionary.
- Size budget: the game code about 50–80 KB; `app.js` is already about 1.66 MB.

## Sessions (credits allowing)

| Session | Work | Done when |
|---|---|---|
| 1 | Spike: trainer geometry out of `H3D`, the game renderer with the world and chase camera; the physics core and `fly.test.mjs` | Tests pass; the plane flies by keyboard in the preview |
| 2 | Control surfaces, instruments, the "what is happening" line, touch controls, the cockpit camera | It flies well on desktop and on a phone |
| 3 | Exercises 1–8, the lesson links, sound, reduced motion, aria-live | Every exercise can be done by keyboard and by touch |
| 4 | Translations, speed tuning on a phone, final checks; ship when the user asks | `missing.py` prints nothing; checked on desktop and phone |

Then Go deeper batch 2.
