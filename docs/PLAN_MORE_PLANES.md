# Plan: more planes in Let's fly!

Written on 2026-12-25, after the user asked for more planes in the game.

**Status, 2026-12-25:** session 1 shipped (PR #74). Sessions 2 and 3 (the glider: flight, rising air, shape, cockpit, three
exercises, picker, texts in four languages) shipped 2026-12-25 (PR #75). Session 4 (the floatplane's water: floating, the hump,
take-off from and landing on the lake, spray and wake, hints, `floatplane.test.mjs`) and session 5
(its shape and cockpit, jetty with a second floatplane, exercises `hump`, `splash` and `circuit`, guidance to the lake, picker, texts
in four languages) shipped 2026-12-25. Session 6 (the airliner's flight:
large airport with runway 05/23, slow engines, fly-by-wire, folding wheels, spoilers, reverse thrust, hints in four languages,
`airliner.test.mjs`) and session 7 (its shape with folding wheels and
spoilers, cockpit with five screens, exercises `depart`, `wide` and `arrive`, wheels button for touch and controller, picker,
airliners parked at the terminal, texts in four languages) shipped 2026-12-25. With them came
"Fly freely" on every aircraft's start card. All seven sessions are done.

**Order:** make room for several aircraft → glider → floatplane → airliner. Each aircraft ships on its own, so the user
can fly it before the next one starts.

## Goal and limits

- A visitor picks an aircraft, then flies it freely or with guided exercises, as with the trainer today.
- Each aircraft must teach something the others cannot: the glider, flying without an engine; the floatplane, leaving
  the water; the airliner, weight and planning ahead.
- The trainer flies exactly as it does now. The existing checks in `tools/tests/fly.test.mjs` (330) must keep passing
  unchanged.
- As before: no scores or timers, no named types, liveries or logos, no downloaded assets, nothing new in
  localStorage. Everything is drawn in code. Phones must stay smooth.

## What ties the game to the trainer today

All in `tools/game/fly.js` (installed by `tools/game/fly.py`), except the last row.

| Part | Now | Needed |
|---|---|---|
| Flight numbers | One fixed set, `P` | One set per aircraft; `P` points to the chosen one |
| Constants inside `step()` | Tyre grip (3000 and 8000), hardest touchdown (3.2 m/s), turning and damping factors, propeller speed | Moved into the set, with the trainer's present values |
| Start positions (`newState`) | 33.4 and 41.2 m/s, height of the wheels, runway start | Per aircraft |
| Speeds in the hints (`what`, `labels`, `read`, `hear`) | 45, 50 and 55 kt and others written in | Taken from the set |
| Exercises and "Show me" (`EX`, `pilot`) | Trainer speeds, runway 09, glide ratio 7.4 | A list per aircraft; the holding functions (speed, bank, heading) are shared |
| Outside model (`planeHD`) and moving parts (`hingeOf`) | Trainer only | A model function per aircraft, in the same mesh format |
| Cockpit (`cockpitMesh`, `panelDraw`, yokes, knobs) | Trainer only | One per aircraft |
| Cameras and the stand-by aircraft on the apron | Trainer's size | Distance and eye point per aircraft |
| Page texts, start card, settings (`Main.dc.html`) | "Fly the two-seat trainer…" | An aircraft picker, and texts per aircraft |

## Part 1: room for several aircraft

- `PLANES = { trainer, glider, … }`, each with: numbers, starts, controls it has, model, cockpit, exercises, hints.
- **Picker:** a row of small side-view pictures above the game (the site's own drawings), and the same choice on the
  start card. Changing aircraft starts a new flight.
- **Links:** `#fly/glider` opens an aircraft and `#fly/glider/soar` an exercise. All present links (`#fly/takeoff` …) keep
  working and mean the trainer. The aircraft's anatomy page and lesson get a "Fly it" link when it ships.
- **Controls follow the aircraft:** the throttle is hidden in the glider, and its flap button becomes airbrakes. The
  keys and game controller keep the same places.
- **Speed and memory:** a model is built only when its aircraft is chosen, and the previous one is released. Aim for no
  more triangles than the game's trainer (about 22,000). The anatomy models hold up to three times as much data, so
  they are the pattern for the shapes but are not used as they are.
- **Proof that nothing changed:** record the trainer's path in a few fixed flights before the change (take-off, turn,
  stall, landing, crosswind) and compare them step by step afterwards.

The picker appears only when the glider is ready, so this part changes nothing a visitor can see.

## Part 2: the glider

**Numbers** (typical two-seat trainer glider, the same figures as the glider lesson): 600 kg, span 18 m, best glide 34.

Tried in the game's own flight model on 2026-12-25:

| | Glider | Trainer now |
|---|---|---|
| Best glide ratio | 34 at 50 kt | 9.5 at 59 kt |
| Least sink | 0.66 m/s at 39 kt | 2.8 m/s |
| Stall, wings level | 38 kt | about 46 kt |
| Airbrakes half and fully out | glide ratio about 12 and 7 | – |
| Circling at 40° of bank | 74 m radius, 19 s a turn, sinks 1.0 m/s | – |
| From 600 m in still air | about 20 km, or 15 minutes | about 6 km |

Left alone for a minute it stayed steady at a ratio of about 33. The least-sink speed is too close to the stall for a
beginner, so the exercises circle at about 45 to 50 kt.

**Rising air**
- Thermals: columns about 300 m across, strongest in the middle (4 m/s at midday, less in the morning or in clear weather), with gently sinking air around
  them. Each stands under a puffy cloud and moves with it in the wind. They reach the cloud's base.
- A hill with the wind on it gives a band of lift along its slope. Left out for now.
- Rising air acts only in glider flights, so the trainer's flights stay the same.
- A help for beginners, which can be switched off: a faint shimmer shows the column.

**What it needs**
- Outside: long thin wings that bend slightly in flight, T-tail, one main wheel, airbrakes that rise from the wings.
- Cockpit: stick, airspeed, altimeter and a large **variometer** with its beep: faster when climbing, a low tone when
  sinking. The sound follows the game's sound button.
- One wheel: the wings are held level by an unseen helper at low speed, and one tip goes down at the end of the roll.
- Start: in the air at 600 m, just released from the tow. A real tow behind the trainer is a possible extra.

**Exercises:** (1) find the best glide speed; (2) find a thermal, circle and gain 200 m; (3) land with the airbrakes.
**Lesson links:** How a glider stays up, steps 1, 4 and 6.

## Part 3: the floatplane

**Numbers** (typical single-engine floatplane): 2,300 kg, wing 23 m², stall with flaps about 56 kt as first tried, which
is too high for a relaxed take-off; aim for 48 to 50 kt with more flap lift or less mass.

**The lake is big enough.** Its water is about 880 to 1,000 m across. A simple take-off sum, with water drag of 22% of
the weight at the hump, gives a run of about 270 m with 320 kW and 370 m with 260 kW.

| Direction from the lake | Climb needed over the shore |
|---|---|
| North to north-east, towards the airfield | 2 to 6° |
| East round to south | 6 to 14° |
| South-west round to north-west | 8 to 17° |

So the first take-off heads north. Lower the ground at the lake's southern end, as is already done in line with the runways, so
one can also approach from there.

**Water in the flight model**
- Two floats with a few points each: buoyancy by depth, drag that rises to the hump and falls once the floats skim, and
  a small water rudder for steering. No brakes: it drifts until it is tied up.
- The hump must be felt: with the stick held wrongly it ploughs on and does not get faster.
- Small waves with the wind; none in calm air. Touching the water nose-first or too hard stops the flight, as on land.
- Trees, the shore and the river: running aground stops the flight with a calm line. The river (24 m wide) is not for
  landing.

**What it needs:** the outside model with floats, struts and water rudders; spray and a wake, fewer on phones; a jetty with
a second floatplane; a cockpit close to the trainer's, which saves work.

**Exercises:** (1) over the hump and off the water; (2) a circuit back to the lake; (3) land on the water.
**Lesson link:** How a seaplane leaves the water, steps 2 to 4.

## Part 4: the airliner

**Numbers** (the lessons' own airliner): 64 t, wing 122.6 m². Stall about 145 kt clean, 120 kt for take-off and 106 kt for landing;
approach at about 138 kt.

**The runways are too short.** The simple sums give a take-off run of about 810 m with no margin, and about
1,300 m to land and stop. The present runways are 900 and 1,100 m long. It needs a new airport with a **2,500 m** paved runway, a
terminal and approach lights, on the flat plain at the edge of the present world. The two small fields stay as they are.

**The world is large enough** for a circuit: 24 km takes about 5 minutes at 160 kt, and a turn at 25° of bank has a radius of
1.5 km. At 250 kt the radius is 3.6 km, so flights stay slow and low.

**What it needs**
- Heavier wheels: with the trainer's wheel springs a 64 t aircraft sinks to the ground at once; scaled ones hold it.
- Slow engines that take several seconds to answer, spoilers, reverse thrust, retracting gear and automatic brakes.
- A sidestick that sets a roll rate, with the bank held when released and gently limited.
- A new cockpit with screens: speed, attitude, height and heading on one, with the approach guides. The flight deck page and the
  instruments lesson already show this layout.

**Exercises:** (1) take off and retract the gear; (2) a gentle turn, planned ahead; (3) fly the approach and land.
**Lesson links:** From gate to gate, steps 2, 5 and 6; Landing gear and brakes.

## Not in this plan

- **KAAN or another fighter:** at 300 m/s it crosses the whole 24 km world in about 80 seconds. It needs a far larger world first,
  and would carry no weapons.
- **Helicopter:** it needs its own flight model for hovering. Better as a separate plan.

## Sessions

| # | Contents | Ship |
|---|---|---|
| 1 | Aircraft sets, trainer moved into one, comparison test, links | Yes, with no visible change |
| 2 | Glider flight, thermals, airbrakes, variometer sound, tests | No |
| 3 | Glider model, cockpit, exercises, picker, translations | **Glider** |
| 4 | Water in the flight model, lake shore, spray, tests | No |
| 5 | Floatplane model, cockpit, exercises, jetty, translations | **Floatplane** |
| 6 | Large airport, airliner flight, engines, wheels, tests | No |
| 7 | Airliner model, screens, exercises, translations | **Airliner** |

Stop after any shipped aircraft if the game feels complete.

## Checks each session

- All 330 present flight checks, and the trainer's recorded flights unchanged.
- New checks per aircraft: stall, best glide or climb, take-off and landing distance, turn radius, steady hands-off flight,
  and "Show me" completing each exercise at 30 and 60 frames a second, in calm air and in wind.
- Frame rate with a slowed processor at phone size, on Low, Medium and High, and memory after changing aircraft ten times.
- Four languages, 375 px wide, sideways, full screen, touch, keys and game controller, reduced motion.
- A real iPhone: only the user can do this. It should happen before session 4.

## New words

About 40 to 60 strings per aircraft. The site already has thermal, variometer, airbrakes and hump speed in all four
languages; use the same words. The DHMİ dictionary has "Glider" but none of those, so the user should check new Turkish.
Turkish uses "sen".

## Risks

1. **Phones:** the game is already heavy, and the iPhone check is still open. Only one aircraft is loaded at a time.
2. **The trainer changing by accident:** the reason for the recorded flights in session 1.
3. **Water that feels wrong:** the hardest physics here. It gets a session of its own.
4. **The numbers above are first tries**, from the game's model and simple sums, not data of any real type. They will be tuned.

## Choices for the user

The first option is what will be built unless the user says otherwise.

1. **Glider start:** in the air after release, or behind a tow plane (about one session more).
2. **Seeing thermals:** a faint shimmer that can be switched off, or clouds only.
3. **Airliner:** decide after the floatplane, or drop it now.
