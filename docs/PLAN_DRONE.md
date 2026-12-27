# Plan: a drone in Let's fly!

Written on 2026-12-27, after the user asked for it. The lessons "How a drone flies" and "Flying without a pilot on board" are already on
the site; this is the sixth aircraft in the game. **Status:** session 1 (flight, place hold,
battery, return home, fence, controls, checks) and session 2 (shape, meadow, power line, the drone's camera, the
pilot's view with its arrow, sound) built on 2026-12-27.
Session 3 (display, hints, start card, three exercises, picker, links, corner map, translations) built the same
day: the drone is on the page for everyone, at `#fly/drone`. All three sessions are done.

## Goal and limits

- What only it can teach: flying something **you are not sitting in**. Its nose may point at you, it gets small quickly, the wind carries
  it, and the battery decides when to come home.
- A beginner hovers within half a minute. A real drone of this kind holds its place by itself, so this is honest, not extra help.
- It shows good habits without preaching: in sight, below 120 m, far from airports and people.
- The other five aircraft fly exactly as now; all their checks keep passing.
- As before: no scores or timers, no named types or logos, our own design, nothing downloaded, nothing new in localStorage, phones stay
  smooth. No weapons, and no filming of people.

## Numbers

**The lesson's own drone:** 1.4 kg, four rotors 24 cm across, a battery of 70 Wh. Tried in a small prototype on 2026-12-27 (momentum theory;
its drag, the losses and 25° of lean at most are our own assumptions):

| | First try |
|---|---|
| Power to hover | 153 W, as in the lesson |
| Hovering on 85% of the battery | 23 minutes, as in the lesson |
| Least power | about 148 W, near 5 m/s |
| At 10 and 15 m/s | 177 and 281 W, leaning 6° and 12° |
| Climbing at 4 m/s | 205 W |
| From a hover to 10 m/s | 2.4 s and 12 m |
| From 10 m/s to a stop | 2.5 s and 12 m |
| In a gusty 10 kt wind, holding its place | moves about 0.1 m, leans up to 4° |
| The same wind for a minute, only held level | 190 m away |

Limits in the game: 15 m/s (54 km/h), 4 m/s up, 3 m/s down and slower near the ground, 120 m high.

## Where it flies

The lesson says to stay away from airports and never to fly over crowds, so it cannot start at the airfield like the others.

- **The meadow:** the mat lies at [-3825, -2925], open land without trees, 5 km from the nearest runway and from the village, and off
  every runway's line. The ground is level for 45 m round the mat, so it needs no raised pad; the hills begin about 100 m to the west.
  `MEADOW` in `fly.js` already holds where the masts, wires, barn, pond and trees stand (the flight stops on them); session 2 draws them.
- On it: a landing mat, the pilot standing beside it with the controller, a small van and a windsock.
- Within 300 m: **a power line** with seven masts, a barn, a pond, a hedge and a few trees. The new things to look at up close live here.
- **The fence:** 500 m around the pilot and 120 m up. The drone stops softly there, and a hint says why. The corner map shows it.
- The fields are drawn for aeroplanes, in cells of 125 to 250 m. From 2 m up they look empty, so the meadow gets its own finer ground: grass tufts, flowers and
  tracks, drawn only when the drone is flown.

## How it flies

The lift, power and lean ideas of the helicopter's model, in a small model of its own, chosen by its set (`P.quad`):

- **Four rotors.** Each has its own speed, worked out from the lift, lean and turn asked for, as in the lesson. They can be heard and, close up, seen.
- **Leaning** moves it, quickly: full lean in under half a second.
- **Holding its place:** let go, and it stops and stays, wind or not.
- **Without position hold** (a setting, like the helicopter's help): it still levels itself, but drifts with the wind.
- **Battery:** the power empties it. At 25% a hint says to come back; at 15% it flies home by itself, or sooner when the trip
  against the wind needs more (15% was not enough from the fence into 16 kt with gusts); at 5% it lands where it is.
- **Return home:** climbs to 30 m, above everything in the meadow, flies back, and lands on the mat. Moving the stick takes over again.
- **What ends a flight:** touching the mast, wires, trees or water, or a hard or tilted landing. Calm lines, as now.
- **Left out:** a failed motor (this drone cannot fly on three), sinking into its own downwash, icing, and tricks.

**Honest shortcut:** 23 minutes is too long for an exercise. The third one therefore starts with the battery at 30% and says so; the battery never runs faster than it should.

## Controls

| | Helicopter | Drone |
|---|---|---|
| Lever on the right | Collective | **Up and down**; let go, it holds the height |
| Stick, or arrow keys | Lean and move | The same, seen from the drone's nose |
| Left and right buttons | Pedals | **Turn on the spot** |
| Brakes, flaps | Brakes only | Neither |
| Extra button | Engines | **Return home** |

Same places and directions as the helicopter's, so nothing new to learn. Game controllers work as with the others.

## Views

1. **Behind it**, about 3 m back: the start view.
2. **From its camera**, in place of the cockpit: no panel, only the picture, height, distance, battery and a level line.
3. **From the pilot**, standing on the meadow. This is the view that teaches: at 100 m the drone is only a dot, and with its nose towards you left and right
   swap. A small arrow shows where the nose points.

The height and speed tapes show **metres and km/h** here, with distance to the pilot and battery as the two gauges. The angle of attack, rotor
and navigation parts are hidden.

## Looks and sound

- **Shape:** the drone of the lesson, round and smooth: body, four arms, motors, blades that become soft discs, battery, landing legs, a camera that stays
  level, red and green lights. At most 12,000 triangles, no parts cutting through each other. The lesson's side and cutaway drawings are the pattern.
- **Ground wind:** a small ring of bending grass below 1.5 m; none with reduced motion.
- **Sound:** a high hum made of four slightly different notes that rise and fall with each rotor, and fade with distance in the pilot's view.

## Exercises

1. **Hold still:** lift off to 3 m, stay over the mat, turn once round, let the wind push, and land. *Links to: How a drone flies, steps 2 and 4.*
2. **Check the mast:** fly to the power line, stay 5 to 10 m from the mast's top, look at it with the camera from two sides, and come back. A soft ring shows the
   place to stand still in. *Links to: Flying without a pilot, step 6.*
3. **Time to come home:** the battery starts at 30% and the wind blows away from the mat, so the way back takes more. Turn round in time, then press Return home and watch it land. *Links to: Flying without a
   pilot, step 5.*

"Show me" flies all three. "Fly freely" works as with the others. The drone and autonomy lessons get a "Fly it" button to it; the air taxi lesson keeps the
helicopter.

## Sessions

| # | Contents | Ship |
|---|---|---|
| 1 | Flight, place hold, battery, return home, fence, controls, checks | No |
| 2 | Shape, camera and pilot's view, the meadow, power line, sound | No |
| 3 | Display, hints, exercises, "Show me", picker, links, four languages | **Drone** |

It stayed hidden (`soon`) until session 3. Each session ends with all tests passing.

## Checks

- All present checks, unchanged, and the trainer's recorded flights.
- New `drone.test.mjs`: the table above; the same 153 W and 23 minutes as the lesson's calculator; hover for a minute in calm air and in 10 and 16 kt of
  wind; the fence from every side; return home from 500 m, in wind, and past the mast and barn; battery steps; each kind of bad touchdown; the mat level and no ground showing through; "Show me" at 30 and
  60 frames a second.
- The meadow is at least 5 km from every runway and from the village.
- Phone size with a slowed processor, all quality levels, touch, keys and controller, sideways, full screen, reduced motion, day, night and rain, four languages.
- A real iPhone: only the user can do this.

## New words

About 50 strings. Drone, return home, geofence, remote pilot and lost link are already in the glossary in all four languages; use the same words. Turkish
uses "sen" and "dron". The user should check new Turkish.

## Risks

1. **The world is built for big aircraft.** Close to the ground it may look bare, and the camera now cuts off everything nearer than 1 m. Session 2 starts with a
   test picture of the meadow, before anything else is drawn.
2. **Speed on phones:** the finer meadow costs time. It replaces far scenery the drone never sees from below 120 m, and is thinned on lower quality.
3. **Too easy:** with place hold there is little to do. The mast, the wind and the pilot's view bring the challenge.
4. **The pilot's view is confusing at first.** So it is not the start view, and the arrow helps.
5. **Wires are thin** and hard to see and to hit fairly. They get a wider safe distance, and the hint comes before the touch.

## Choices for the user

The first option is what will be built unless the user says otherwise.

1. **Which drone:** the lesson's small one (1.4 kg), so the numbers match; or a larger work drone of about 6 kg and over a metre across, easier to see but new to the
   site.
2. **Start view:** behind the drone; or from its camera.
3. **Fence:** the drone stops softly at 120 m and 500 m; or only a hint, and it flies on.
