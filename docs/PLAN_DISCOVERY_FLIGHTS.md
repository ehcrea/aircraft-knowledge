# Plan: discovery flights in Let's fly!

Written on 2026-12-29, after the user asked for it. **Status:** planned, nothing built yet.

## Goal and limits

- Short, calm trips with places to find. The exercises teach how to fly; these give a reason to look out of the window.
- For children who come from Young explorers, and for anyone who wants an easy first flight.
- **No scores, timers, stars or counts of what was missed.** Places can be found in any order, and a trip can be left at any moment.
- As before: civil aircraft only, no named places, types or logos, our own drawings, nothing downloaded, nothing stored, phones stay smooth.
- The exercises and free flight stay exactly as they are; all their checks keep passing.

## The three trips

| Trip | Aircraft | Places | Length |
|---|---|---|---|
| **The castle and the lake** | Trainer, starts in the air | Lake, castle, bridge, jetty, home airfield | about 4½ minutes |
| **The windmill and the village** | Helicopter, starts on its pad | Hilltop pad, windmill, church, landing beside the village | about 4 km; to be timed |
| **The big airport** | Airliner, starts in the air | Home airfield, high hills, big airport | about 5½ minutes |

Tried on 2026-12-29 with a simple autopilot in the game's own flight model. The helicopter's trip was only measured on the map.

| | Trainer | Airliner |
|---|---|---|
| Seconds between places | 65, 36, 43, 46, 77 | 109, 169, 47 |
| Lowest above the ground | 146 m | 646 m |
| Steepest bank | 24° | 23° |

169 seconds without anything to find is long. The airliner's trip gets one more place on the way, or a start nearer to the hills.

## What is there and what is new

There already: the lake, jetty and boathouse, the river, the village with its church and clinic, the roads, five helicopter pads, the small airfields,
the high hills, and the big airport with its terminal and tower.

New, each an original, simple shape with soft edges and a shadow:

| New | Where (x, z) | Why there |
|---|---|---|
| **Castle ruin:** two round towers, a broken wall, a gate | [-1900, 3200], a hilltop 149 m high | 1.5 km from the lake, on the skyline from the start |
| **Windmill:** white tower, four slowly turning sails | [2300, -2500], a hilltop 146 m high | 0.9 km from the village |
| **Stone bridge** with three arches, and a farm road | about [-1140, 4880], over the river | 2 km up the river from the lake |

At most 6,000 triangles for all three. They also show in free flight, except for the drone, whose meadow is far away. Trees keep clear of them. Flying into
them ends the flight, as the ground does.

**The river:** its ground rises from the lake (0 m) to about 80 m at its far end. So the texts say that it flows **into** the lake, never out of it.

## How a trip works

1. **Pick it** on the start card ("Go exploring") or from the exercise menu, where the trips stand apart under their own heading.
2. **A soft mark** stands over the next place, with its name and distance. At the edge of the picture it becomes an arrow. The corner map shows all places.
3. **Come near** and it counts as found: within 500 m for the trainer and helicopter, 1 km for the airliner. Nobody needs to fly low or exactly over it.
4. **A card** at the side says one or two sentences about the place for about 10 seconds. The flight goes on behind it. It can be closed.
5. **At the end:** "You found them all", a link to the lesson that fits, the next trip, or "Fly on". Landing is never required, except that the helicopter's
   last place is a landing pad, and hovering near it is enough.

**After a stop** (ground, water, hill) the trip starts again in the air near the last place, and the places found stay found.

**Show me** flies each trip, as it flies the exercises. Any control takes over.

**The easy setting:** the present flight help already holds the height and levels the wings when the keys are let go. The trips start in calm, clear weather
at midday. Nothing about the flying itself changes.

## What the cards say

First drafts, at the reading level of Young explorers. Facts are checked against sources in session 1.

- **Lake:** The water shows you the wind. Ripples mean it is blowing.
- **Castle:** People built castles on hills to see far. From up here, you see even further.
- **Bridge:** Pilots look for bridges, rivers and roads to know where they are.
- **Jetty:** Floatplanes are tied up here, like boats.
- **Home airfield:** Can you see the long strip of grass? That is the runway.
- **Hilltop pad:** A helicopter needs only a small flat place to land.
- **Windmill:** The sails turn in the wind. They have a shape like wings.
- **Village:** From above, you can see how the streets meet at the church.
- **High hills:** Air is pushed up when wind blows against a hill. Gliders use that to climb.
- **Big airport:** The tall tower is where controllers watch the aircraft.

Links at the end: flying by landmarks → finding the way; helicopter → how a helicopter flies; big airport → air traffic control.

## Ways in

- The start card of Let's fly!, for these three aircraft.
- The last page of Young explorers, in place of its plain links to the aircraft. It shows the airliner, helicopter and floatplane now; the
  floatplane would give way to the trainer.
- Own addresses: `#fly/castle`, `#fly/helicopter/windmill`, `#fly/airliner/airport`.

## Sessions

| # | Contents | Ship |
|---|---|---|
| 1 | Castle, windmill, bridge; finding places, marks, cards, starting again; the castle trip, in English; sources for the facts | No |
| 2 | The other two trips, "Show me", ways in, map, sound for a found place, four languages, all checks | **Discovery flights** |

They stay hidden until session 2 (now only with `?flydebug#fly/castle`).

**Session 1: built and shipped 2026-12-29.** What differs from the plan:

- "Show me" for the trainer's trip is already there (`tripPilot`); session 2 needs it for the helicopter and the airliner.
- The flight help does more on a trip, and only there (`S.trip`, `tripLow`): the wings come level when the keys are let go, and below 150 m over the ground
  ahead the plane climbs back by itself. Without it, a child who only steers left and right came down after 2 to 3 minutes.
- The jetty counts only after the castle, as it lies beside the lake. Between two cards there are at least 6 seconds.
- A trip starts pointing at its first place. The farm road ends at a farm (house and barn) east of the bridge.
- The lake's card: "Look at the water. When the wind blows, you can see ripples on it." The day of the trip is calm.
- Facts checked by web search on 2026-12-29: castles on hills (kidsdiscover.com, Wikipedia "Hill castle"), finding the way by landmarks (FAA Pilot's Handbook,
  chapter 16), ripples and docks (FAA Seaplane Handbook, AC 61-21A chapter 15). Search summaries only; the documents were not opened. The cards of the other two trips are still to check.

Still for session 2: a next trip at the end, "Try again" words for the helicopter ("You touched a building" is there), about 35 strings to translate.

**Session 2: built and shipped 2026-12-29.** What differs from the plan:

- The airport trip starts north of the home airfield and has the lake as an extra place, so no gap is longer than a minute.
- The windmill trip ends low over the pad beside the church: letting go there shows how a helicopter hovers.
- The windmill card no longer says the sails are shaped like wings (old ones hardly were), only that both work with moving air.
- The flight help also keeps the helicopter and the airliner clear of the hills, on trips only.
- The trips have their own box "Go exploring" under the picture, a button on the start card and a flag in the exercise menu.
- A found place has a soft two-note sound, the last one three notes. At the end there is a link to the next trip.

## Checks

- All present checks, unchanged, and the trainer's recorded flights.
- New `discover.test.mjs`: each trip flown to its end by "Show me" at 30 and 60 frames a second; places found in any order; starting again after a stop keeps
  them; no more than about two minutes between places; the new buildings stand on the ground, clear of trees, roads, pads and the runways' approaches.
- A child's flight: only left and right pressed, now and then. It must not end on the ground.
- Speed before and after on a slowed processor, all quality levels, day, night and rain, touch, keys and controller, sideways, full screen, reduced motion (still
  sails, no moving mark), four languages.
- A real iPhone, and a real child: only the user can do this.

## New words

About 45 strings. New for Turkish: keşif uçuşu, kale kalıntısı, yel değirmeni, taş köprü. The user should check them. The cards are not read aloud in the first
version: recordings cost credits, and a voice competes with the engine. The texts are written so that they can be recorded later.

## Risks

1. **Reading while flying is hard for a child.** So the sentences are short, the plane holds itself level, and the card stays long enough. Pausing for each
   card is the fallback.
2. **The picture gets full** on a phone: mark, card, display and buttons. The card takes the place of the exercise box, never a new one beside it.
3. **Speed on phones:** three small buildings cost little, but they are measured.
4. **The bridge must meet the river** as it is drawn on the terrain. It is built from the river's own line, with a test.

## Choices for the user

The first option is what will be built unless the user says otherwise.

1. **How many trips:** three; or a fourth for the floatplane, past the castle and down to the jetty.
2. **Cards:** the flight goes on while a card shows; or it pauses until the card is closed.
3. **The mark:** always shown; or only after half a minute, so that children search first.

## Later

- The drone looking for things on its meadow: the barn, the pond, the hedge.
- A glider trip that follows birds and clouds.
- The cards read aloud.
