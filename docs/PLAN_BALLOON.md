# Plan: a hot-air balloon in Let's fly!

Written on 2026-12-29, after the user asked for it. The lesson "Lighter than air" and the balloon stop of Young explorers are already on the
site; this is the seventh aircraft in the game. **Status:** all three sessions built on 2026-12-29.

## Goal and limits

- What only it can teach: flying **without steering**. You choose the height, and the wind at that height chooses the way.
- It also teaches **thinking ahead**: the balloon answers a burn many seconds later.
- The calmest flight in the game. A child can fly it with one button.
- The other six aircraft fly exactly as now; all their checks keep passing.
- As before: no scores or timers, no named makers, logos or markings, our own design, nothing downloaded, nothing new in localStorage, phones
  stay smooth.

## Numbers

**The lesson's own balloon:** 2,200 m³ on a 10 °C morning. Loaded weight 560 kg without the air inside (our choice; the lesson says it can lift about 660 kg at
100 °C). Tried in a small prototype on 2026-12-29. The heat lost through the cloth, the drag, the share of the flame that heats the air and
the vent's flow are our own assumptions:

| | First try |
|---|---|
| Warm air needed for level flight at 200 m | about 83 °C |
| Holding a height | burns of about 4 s, one every 30 s; about 22 kg of gas an hour |
| One burn of 4 s from level flight | climbs at 0.4 m/s after 20 to 30 s, level again after 50 s |
| One burn of 8 s | climbs at 1.2 m/s after 30 to 40 s |
| Vent open for 4 s | descends at 0.9 m/s after 10 s, 2.5 m/s after 30 s |
| No burning for a minute | descends at 1.7 m/s, and still getting faster |

A burner of 2 MW is within the 2 to 3 MW that Wikipedia gives, and one burn every 30 s fits the 25 to 40 s that Hong Kong PolyU quotes from the
FAA's handbook. Hottest air allowed: 120 °C; a hint comes at 110 °C.

## The wind: what makes it work

Today the wind in the game has one direction at every height. The balloon needs its own **morning wind in layers**, which turns with height:

| Height above the lake | Goes towards | Speed |
|---|---|---|
| Near the valley floor | north-north-west | 2 m/s |
| 200 m | north-north-west | 6 m/s |
| 330 m | east | 6 to 7 m/s |
| 460 m | south | 8 m/s |
| Above 700 m | south | 9 m/s |

Between them it changes smoothly. The pattern is real: in some valleys cool air drains one way in the early morning while the wind above blows the other
way, and balloons fly out low and come back high. Ours turns more evenly than a real one; the page says "often", as the lesson does.

**Tried over the game's real hills:** from the valley to the castle, the lake, the farm, and down again in the first valley. All three were
reached, at least 60 m above the ground all the way, even when the height was corrected only every 30 s.

Only the balloon uses these layers. The weather menu offers it only a clear sky or a few clouds: no rain, gusts, thermals or thick mist, because real
balloons stay on the ground then.

## Where it flies

- **Lift-off:** the valley at [-1340, 4320], south of the castle hill: open and nearly level (2.6 m of difference across 120 m). 4 km from the home runway.
- There: a level patch of grass, a van with a trailer, two helpers, and a small balloon on a string that shows the wind near the ground.
- **To see:** the castle, the lake with its jetty, the stone bridge, the farm. All of them are built already.
- **Landing:** any open grass. Not trees, water, roofs, the castle, or a power line. Session 1 checks which fields are level enough.
- A soft edge about 6 km out: a hint suggests landing or starting again. Nothing pushes the balloon back.

## Time

At real speed the whole loop takes about 15 minutes, and much of it is drifting. So there is a button **"Quicker time"**: three times as fast while nothing
is close. It stops by itself below 60 m, near a place to find, when a hint needs an answer, and at any touch of the burner or vent. The display shows
"3×", so nobody thinks the balloon is that fast. Exercises are short enough to fly without it.

## How it flies

A small model of its own, chosen by its set (`P.balloon`), about 100 lines:

- **Heat:** the burner warms the air inside, the cloth and the vent lose it. Temperature decides the lift, by the lesson's own formula.
- **Slow to answer:** the moving mass is the balloon, its warm air, and part of the air around it: over 4 tonnes.
- **It drifts with the air**, so in the basket there is almost no wind. That surprise gets a hint.
- **Height help** (on at first, like the helicopter's): let go, and short burns by themselves keep the height. Off, the pilot does every burn.
- **Landing:** up to 1.5 m/s is soft; faster gets a calm line; above 3 m/s, or into trees, water, a wall or wires, the flight ends. The basket may lean and slide
  a little in the wind, as real ones do. Then the vent stays open and the balloon softens; it does not collapse on anyone.
- **Gas:** 60 kg on board, enough for over two hours. It is shown, and never runs out in an exercise.
- **Left out:** filling the balloon, turning vents, wind shear that dents the cloth, and flying in formation.

## Controls

| | Drone | Balloon |
|---|---|---|
| Lever on the right | Up and down | **Two large buttons: Burn and Vent** |
| Stick, or arrow keys | Lean and move | Up arrow burns, down arrow opens the vent. **Left and right only turn the view** |
| Brakes, flaps, pedals | None | None |
| Extra button | Return home | **Quicker time** |

On a phone the two buttons are at least 72 px high. On a game controller: right trigger burns, left trigger vents.

## Views and display

1. **From outside**, about 40 m away, with the whole balloon and the ground below: the start view.
2. **From the basket:** its edge, the ropes, and the burner and the glowing cloth when you look up. You can look all round.
3. **From high above**, with the way it is drifting drawn on the ground.

**The display** shows height, climb or descent, temperature inside, and gas. New is a **wind ladder** beside the height: an arrow for each layer, with the
balloon's place on it. It answers "how high must I go to drift that way?" at a glance. The corner map shows the line ahead at the present height.

## Looks and sound

- **Shape:** round and smooth, 16 m across and about 21 m high with its basket: 24 bulging panels in cream, orange and navy, a parachute vent at the top, wires, a
  burner in its frame, a woven basket with padded edges, gas bottles. At most 14,000 triangles, no parts cutting through each other.
- **The flame** lights the cloth from inside, beautiful at dawn. With reduced motion it glows evenly, without flicker.
- **Dawn is the start time**, with a little mist in the valley if phones stay smooth.
- **Sound:** the roar of the burner, and between burns almost silence: a creak of the basket, a far bird, a dog at the farm.

## Exercises and trip

1. **Up and level:** lift off, stop climbing between 80 and 120 m, stay there for half a minute. *Links to: Lighter than air, step 4.*
2. **Find your wind:** a soft ring stands to the east, and the low wind goes north. Climb until the wind ladder points at it. *Step 5.*
3. **A gentle landing:** start at 150 m, come down slowly, and touch an open field at less than 1.5 m/s. *Step 4.*

**Discovery flight "With the morning wind":** castle, lake, bridge or farm, and a landing on any open field. New cards for the wind and the farm; the castle, lake and bridge keep theirs.

"Show me" flies all of them. "Fly freely" works as with the others. The balloon lesson, and the Young explorers balloon stop and last page, get a link to it.

## Sessions

**Session 1 was built on 2026-12-29**, hidden (`?flydebug#fly/balloon`), checked by `tools/tests/balloon.test.mjs`. As built:
- Lift-off after about 9 s of burning. The help holds a height within about 1.5 m with a 4 s burn every 32 s, about 22 kg of gas an hour.
- The loop past the castle, lake and farm was flown with only Burn and Vent: 13 to 14 minutes at normal pace, landing at about 0.7 m/s with the vent held.
- The wind is the stronger version (1.3 times the first table). The top height is 900 m above the lake.
- Still a plain stand-in shape, and the old display. The Burn, Vent and Quicker time buttons are in English only until session 3.

**Session 2 was built on 2026-12-29**, still hidden. As built:
- The shape has 24 bulging panels, a vent that opens, wires, two burners, a woven basket, gas bottles, a pilot and a passenger: just under 14,000 triangles, without the two people and the vent.
- The flame lights the cloth from inside, and the ground and basket near it. It is steady with reduced motion.
- The lift-off field has real grass, the crew's van and trailer, the fan, two helpers and a windsock. The van is solid.
- Views: from outside; from the basket (drag to look all round and up); from above, with dots where the wind takes it in the next 90 s. Low mist at dawn, a little in the morning.
- Sound: the burner's roar, the vent's hiss, and between burns now and then a bird, the farm's dog or the basket's creak.
- 60 pictures a second at phone size with the processor slowed six times. A real iPhone still has to be tried.
- Also corrected: on browsers without WebGL 2, shadows let the page shine through (all aircraft).
- For session 3: with a keyboard one can turn but not yet look up or down in the basket. The start card, display and start buttons still speak of a runway, throttle and flaps.

| # | Contents | Ship |
|---|---|---|
| 1 | Heat and lift, wind layers, height help, landing, quicker time, controls, checks | No |
| 2 | Shape, flame, basket view, lift-off place, sound | No |
| 3 | Display with wind ladder, hints, exercises, trip, "Show me", picker, links, four languages | **Balloon** |

**Session 3 was built on 2026-12-29**, and the balloon is offered on the page. As built:

- The display: temperature inside, the wind ladder, height, climb, gas and drift. The ladder's arrows are drawn as seen from where one looks, so an arrow pointing up leads into the picture. A rung that leads within 20° of the goal is lit.
- Exercises `float`, `layers` and `touch`, and the trip `morning` (castle, lake, farm, then any open field). The autopilot flies the trip in about 17 minutes of flying time, up to three times quicker where nothing is close.
- "Find your wind" opens facing the ring. Q and E look down and up. The button is called "Burner", because "Burn" is already the combustion step in the engine lesson.
- The texts state no limits from a flight manual, so none was opened.

It stayed hidden (`soon`) until session 3. Each session ends with all tests passing.

## Checks

- All present checks, unchanged, and the trainer's recorded flights.
- New `balloon.test.mjs`: the table above; the same lift as the lesson's calculator; ten minutes at one height with the help; the wind's direction and speed in each layer; the
  loop with corrections every 2 and every 30 s; the same flight at normal and quicker time; each kind of landing; no way to pass 120 °C with the help on; "Show me" at 30 and 60
  frames a second.
- A child's flight, simulated: only Burn, pressed at random. It must not end in a hard landing within the first two minutes.
- Phone size with a slowed processor, all quality levels, touch, keys and controller, sideways, full screen, reduced motion, all times of day, four languages.
- A real iPhone: only the user can do this.

## Facts still to check

- The FAA's handbook refuses automated reading, so its burn interval comes from PolyU's page. Its power, temperature and vent figures come from Wikipedia. Search
  summaries of several makers' flight manuals (not opened) give 5 m/s (1,000 ft/min) as the most for climb and descent; our help stays below that. Open one before the texts of session 3.
- Accident reports name wind limits from 7 kt (the most shown in one type's landing tests) to 15 kt (one operator's rule for flying at all). Ours lands in about 4 kt.
- Albuquerque's morning winds, for the layers: US National Weather Service, https://www.weather.gov/abq/clifeatures_balloonfiesta
- Steering and burning: https://www.polyu.edu.hk/aae/AAEVirtualLab/modules/hot-air-balloon/steering.html and `burner.html` beside it.

## New words

About 60 strings. Burner, envelope and buoyancy are in the glossary in all four languages; use the same words. New: basket, vent, wind ladder, quicker time, lift-off.
Turkish uses "sen". The user was asked about "brülör" and "kubbe" on 2026-12-29 and has not answered yet. "Kapak" (vent) is new.

## Risks

1. **It may feel too slow.** The quicker time, near landmarks and the exercises help. Try it early in session 1, before anything is drawn.
2. **The delay confuses at first.** The height help is on, and a small arrow shows the height the balloon is heading for.
3. **The wind ladder is a new idea.** It must be clear without words. Session 3 starts with it.
4. **Low over trees and houses,** the world is seen for longer and closer than from an aeroplane. The farm may need more detail.
5. **Speed on phones:** the balloon fills much of the picture and glows. The glow is part of its colours, not a new light.

## Choices for the user

The first option is what will be built unless the user says otherwise.

1. **Height help:** on at first; or off, so every burn is yours.
2. **Time:** a "Quicker time" button; or always real speed.
3. **Start:** on the ground, ready to lift off; or already in the air.
4. **Colours:** cream, orange and navy like the game's trainer; or a rainbow of panels for children.
