# Plan: a helicopter in Let's fly!

Written on 2026-12-26, after the user asked for it. The lesson "How a helicopter flies" is already on the site; this is the
fifth aircraft in the game.

**Status, 2026-12-26:** the user said yes to building it, with the GÖKBEY page as session 4. Session 1 (how it flies) is built, on branch `helicopter`, hidden from visitors (`soon`); see it with
`?flydebug#fly/helicopter`, and session 2 (its shape, cockpit, pads, rotor wind and sound) is built too. Pads: home and the large airport lie flat; the hilltop [1303, -1254], the village and the lake shore are raised, with grass banks, because the ground there is uneven (`PADS`, `padTop`, `padH` in fly.js). Changed from the plan while building: the blades stall when the rotor turns
too slowly; the rotor stores more spin (J 6,000); and with the help on, raising the lever below about 9 m without engines spends only the spin a soft
touchdown needs. **For session 3:** the lever's middle (hold the height) is hard to find with keys, so give it a notch or let it spring back; hide
the flaps and the angle-of-attack gauge; words for the `h…` hints, `blade` and `tip`; a button for the help (`C.raw`) and one for the engines (`C.off`). Earlier the same day the user chose the T625 GÖKBEY as the model for it: see the next section.

**Session 3, 2026-12-26:** built. The helicopter is in the aircraft list, with its own display (power, rotor, slide line), a lever that springs back to the height hold, hints, three exercises with "Show me", links from the lesson and the anatomy page, and all four languages. Shipped the same day (PR #86).

**Session 4, 2026-12-26:** built on branch `gokbey`: the GÖKBEY page in Aircraft anatomy (`tools/drawings/gokbey.py`, `gokbey()` in model3d.js), 27 parts in four views and 3D, all four languages. All four sessions are done.

## The pattern: T625 GÖKBEY

The user's choice: <https://www.tusas.com/urunler/helikopter/ozgun-gelistirme/gokbey>.

| Published | | Source |
|---|---|---|
| Length | 15.87 m | maker |
| Main rotor | 13.20 m across | maker |
| Greatest take-off mass | 6,050 kg | maker |
| Crew and passengers | 2 and 12 | maker (Wikipedia counts the crew in the 12) |
| Engines | two turboshafts, 1,024 kW each | Wikipedia |
| Top and cruising speed | 306 and 278 km/h (165 and 150 kt) | Wikipedia |

**Layout, from the maker's pictures:** five main rotor blades; tail rotor high on a swept fin; tailplane with small upright tips; two
engines side by side on the roof; a row of large cabin windows; three-legged landing gear with wheels.

**How it is used:** the size, layout and flight follow it, but the drawing is our own, not traced, with no markings. In the game it is called
"Helicopter", without a name, like the other four. The name belongs on an anatomy page, as with KAAN and HÜRKUŞ (see Choices).

## Goal and limits

- What only it can teach: **standing still in the air**, landing on a spot, and coming down safely without an engine.
- A beginner must be able to hover within a minute. A real helicopter does not let you do that, so the game helps, and says so.
- The other four aircraft fly exactly as now; all their checks keep passing.
- As before: no scores or timers, no named types, liveries or logos, nothing downloaded, nothing new in localStorage, phones
  stay smooth. No weapons.

## Numbers

**5 t in flight, 13.2 m rotor**, about 325 turns a minute. The turns, the mass in flight, the drag and 1,400 kW of usable power are our own assumptions; the
rest follows the table above. Tried in a small prototype on 2026-12-26 (momentum theory with typical losses):

| | First try |
|---|---|
| Power to hover high up | about 960 kW |
| Hover just above the ground | about 700 kW, a quarter less |
| Least power | about 570 kW, at 69 kt |
| Top speed | about 166 kt (published: 165 kt) |
| From a hover to 58 kt | 11 s and 155 m |
| From 58 kt back to a hover, with help | 16 s and 270 m |
| Without engines at 60 to 70 kt | sinks about 10.8 m/s; from 300 m it has 28 s and about 850 m |
| Energy in the spinning rotor | 2.4 MJ: about 1 s of hovering before the rotor is a quarter slower |

To tune: it could climb at up to 17 m/s, too lively for a beginner, so the lever is held to about 8 to 10 m/s. The sink without engines should come
down a little. The lesson keeps its own example of 3.5 t and an 11 m rotor.

**Why help is needed:** in the prototype, one second of stick left it drifting at 3 m/s with no end, 33 m away after
12 s. With hover help it stopped by itself after 4 m.

## How it flies

A flight model of its own, beside the wing's, chosen by the aircraft's set (`P.rotor`):

- **Rotor:** thrust along the rotor's axis, set by the lever. The power it takes follows from the thrust, the speed and the height above the ground
  (ground effect), so the lesson's step 5 can be felt.
- **Turns of the rotor:** steady while the engines run. Without them, air coming up keeps it turning, and pulling the lever uses it up.
- **Tail rotor:** more lever turns the nose, and the pedals stop it. By default the game does this itself, like the auto-rudder now.
- **Leaning:** the stick sets how far it leans, up to about 17°, and the lean moves it. Let go, and it levels.
- **Hover help**, on by default below about 25 kt: with the stick released it brakes to a standstill and holds the height. Can be switched off
  in the settings.
- **Landing gear:** three legs with wheels, so it can also roll slowly on the ground, with brakes. A touchdown that is too fast, sideways or tilted stops the flight, as do the
  blades or the tail touching the ground. Calm lines, as now.
- **Left out:** sinking into its own downwash (vortex ring) and blade stall at high speed; it is simply held below its top speed.

What the game now takes from the wing (stall speed, angle of attack, trim, flaps, the stall warning, the 3° approach) needs
an answer for an aircraft that has none of these.

## Controls

| | Aeroplanes | Helicopter |
|---|---|---|
| Lever on the right | Throttle | **Collective**: up to climb, down to sink |
| Stick, or arrow keys | Pitch and roll | **Cyclic**: lean and move that way |
| Left and right buttons | Rudder | **Pedals**: turn the nose |
| Brakes | Yes | Yes, on the ground |
| Flaps | Yes | Hidden |

The direction of the stick is the one real question (see Choices).

## Display and hints

- Speed, height, climb and compass stay. The angle-of-attack gauge becomes **power**, green, amber and red. A second gauge shows the **rotor's turns**.
- Low and slow, a small **drift cross** shows which way it slides and how fast, since the eye misses this on a screen.
- Hints say what is happening: hovering near the ground, hovering high (more power), gaining lift with speed, rotor slowing.

## Places to land

- A pad with an **H** at the home field, where flights start, and one at the large airport.
- A pad on a **hilltop**, one near the **village** with a small clinic beside it, and one on the lake's **jetty side**, on the shore.
- Each pad: painted circle and H, lights at night, a windsock at two of them, flat ground under it (checked on the ground *as drawn*;
  see the runway fault fixed in PR #85).
- The corner map shows the pads.

## Looks and sound

- **Outside:** the layout above, with round, smooth shapes; about 22,000 triangles at most. Main and tail rotor turn at their own speeds, so the drawing needs a second
  spinning part. At speed the blades become soft discs, and the rotor leans with the stick.
- **Cockpit:** two seats, two wide screens, stick, lever and pedals that move.
- **Downwash:** grass bends and dust or spray spreads in a ring when it is low; fewer pieces on phones, none with reduced motion.
- **Sound:** a low blade beat that grows with the lever, and a turbine whine. Made in code like the others.

## Exercises

1. **Hover:** lift off to 3 m, stay over the H, turn the nose once round, and land.
2. **To the village:** gain speed, feel the needed power fall, cruise at 60 to 80 kt, slow down and land on the pad.
3. **Without engines:** from 300 m, lever down at once, keep 65 kt, raise the nose near the ground, then the lever, and touch down softly
   at the home field.

"Show me" flies all three. **Lesson links:** How a helicopter flies, steps 3, 5 and 6; the lesson and the helicopter's page get a "Fly it" button.

## Sessions

| # | Contents | Ship |
|---|---|---|
| 1 | Flight model, hover help, engine-off descent, controls, checks | No |
| 2 | Model, cockpit, rotors, pads, downwash, sound | No |
| 3 | Display, hints, exercises, "Show me", picker, links, four languages | **Helicopter** |
| 4 | GÖKBEY anatomy page, 2D and 3D, four languages | **GÖKBEY** |

## Checks

- All present checks, unchanged, and the trainer's recorded flights.
- New `helicopter.test.mjs`: power against speed as in the table, hover held for a minute in calm air and in 10 kt of wind, 60 kt and
  back, climb and top speed, engine-off landing from 300 m, each kind of bad touchdown, every pad flat, "Show me" at 30 and 60
  frames a second.
- Phone size with a slowed processor, all quality levels, touch, keys and game controller, sideways, full screen, reduced motion,
  day, night and rain, four languages.
- A real iPhone: only the user can do this. Hovering by thumb is the thing to try first.

## New words

About 60 strings. Collective, cyclic, hover, ground effect and autorotation are already in the glossary in all four languages; use the
same words. The user should check new Turkish. Turkish uses "sen".

## Risks

1. **Hovering by thumb is hard.** Hover help is there for this; it is tuned first, in session 1.
2. **Too much help** would teach something false. The start card says that the game helps, and it can be switched off.
3. **The game is written for wings.** Session 1 therefore starts by listing every place that asks for a stall speed or an angle of attack.
4. **Engine-off landing** may be too hard on a phone. Then the last part gets more help.

## Choices for the user

The first option is what will be built unless the user says otherwise.

1. **Stick direction:** up on the screen (or the up arrow) flies **forward**, which is natural for a helicopter. In the aeroplanes
   up raises the nose, so the two differ. The other way is to keep the aeroplanes' direction.
2. **Hover help:** on, can be switched off; or off, with a button to switch it on.
3. **Pads:** all five, or only the home field and the village.
4. **GÖKBEY anatomy page (confirmed):** a page of its own in 2D and 3D, like HÜRKUŞ, as a fourth session (17th aircraft). The game's model
   can share its shape.
