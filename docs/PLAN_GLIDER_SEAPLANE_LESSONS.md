# Plan: two new lessons, the glider and the seaplane

Written on 2026-12-24. Nothing is built yet. The site has 12 lessons; this adds 2, for 14 in all.

| id | Title | Steps | Group on the overview | Links to |
|---|---|---|---|---|
| `glider` | How a glider stays up | 6 | Flying the aircraft | The glider page; exercise `glide` in Let's fly! |
| `seaplane` | How a seaplane leaves the water | 6 | Inside the machine | The floatplane and water bomber pages |

Each gets what the other lessons have: an animated drawing with captioned steps, words to know, a Go deeper panel
(equations, worked example, calculator, sources), five "Why and how" questions, a number question, four languages.

One session and one pull request for both. `glider` first. They come last in `ORDER` in `lessonkit.py`, after `heli`.

The rules of `PLAN_NEXT_LESSONS.md` still hold: plain words first, formulas only in Go deeper, original drawings with no
makers or types, reduced motion shows each step's end state, and `deep.test.mjs` calculates every number again.

## `glider`: How a glider stays up

**Drawing:** the site's glider from the side over fields, a thermal under a cumulus cloud, and a hill. Step 2 has a height
and distance scale. Step 4 is seen from above, circling in the core.
**Words:** `glide-ratio`, `thermal`, `variometer`, `aerotow`.

1. **Always going down.** A glider has no engine. It flies by sliding gently downhill through the air, and its weight does
   the work an engine would do.
2. **A very flat slope.** A good training glider goes about 34 m forward for each metre it sinks. From 1 km up it can
   glide about 34 km in still air. Long, thin wings make this possible, because they waste little energy at their tips.
3. **Air that rises.** The sun warms some ground more than the rest. Warm air rises from it in a column, a thermal, often
   with a white, puffy cloud on top. If the air goes up faster than the glider sinks, the glider climbs.
4. **Circling.** Thermals are narrow, often 150 to 300 m across, and strongest in the middle. The pilot banks and circles
   there. The variometer beeps faster as the climb gets better.
5. **Hills and mountains.** Wind that meets a slope has to go up, so gliders can fly along the windy side of a ridge.
   Behind mountains the air can swing up and down in waves that have carried gliders above 14 km.
6. **Going somewhere.** Climb, glide to the next cloud, climb again. Between thermals pilots fly faster, to leave sinking
   air sooner. Some carry water in the wings to glide faster, and drop it before landing.

**New glossary words:** `ridge-lift`, `sink-rate`.

### Go deeper

- **Equations:** glide ratio = distance ÷ height = L ÷ D = V ÷ sink rate · climb = rising air − sink rate ·
  best speed with ballast V₂ = V₁ √(m₂ ÷ m₁) · against the wind: glide over the ground = (V − wind) ÷ sink rate.
- **Words only:** the polar curve; the speed for the least sink is lower than the speed for the best glide; a heavier
  glider has the same best glide ratio, only at a higher speed.
- **Worked example: a two-seat training glider, 600 kg, best glide 34 at 90 km/h**
  1. 90 km/h is 25 m/s, so it sinks at 25 ÷ 34 = 0.74 m/s. The drag is only about 173 N.
  2. Its weight therefore supplies about 4.3 kW, about what two electric kettles use.
  3. In air rising at 3 m/s, circling with a sink rate of about 1 m/s, it climbs at 2 m/s: 1,000 m in a little over 8
     minutes.
  4. Against a 30 km/h wind it reaches only about 23 km from 1 km up, not 34.
  5. In air sinking at 1 m/s, the same 90 km/h gives a glide ratio of only about 14.
- **Calculator ("soar"):** height (300–3,000 m), best glide ratio (15–60), speed (70–200 km/h), headwind (−40 to +60
  km/h), air moving up or down (−3 to +5 m/s). Results: sink rate through the air, climb or sink over the ground, distance
  reached. When the air rises faster than the glider sinks, show "climbing" instead of a distance. Note: the ratio is
  taken as fixed; in a real glider it falls away from the best speed.
- **Sources (opened and read while planning)**
  - FAA, *Glider Flying Handbook*, FAA-H-8083-13B (2024): `https://www.faa.gov/sites/faa.gov/files/Glider-Flying-Handbook.pdf`
    (56 MB, say so). PDF page 28: glide ratio. Page 68: ballast. Pages 70–71: the polar, wind and sinking air. Page 173:
    thermals 500 to 1,000 ft across. Chapter 9: slope lift, and waves above 49,000 ft. This is the edition to cite; the
    2013 one (-13A) is replaced.
  - Schleicher ASK 21 figures (34 at 90 km/h, 600 kg, least sink 0.65 m/s): checked 2026-12-24. The maker's page gives 34 and
    0.65 m/s: `https://www.alexander-schleicher.de/en/flugzeuge/ask-21/`. Don't name the type in the lesson text.

### Why and how

1. A glider is climbing. What is really happening? ✔ The air around it rises faster than the glider sinks. ✗ It has a
   hidden engine · ✗ It has become lighter than air · ✗ The pilot is pulling hard on the stick. Step 3.
2. Why are its wings so long and thin? ✔ They waste less energy at their tips. ✗ To carry more people · ✗ To be heavier ·
   ✗ To fold up. Step 2.
3. Why does the pilot circle? ✔ To stay in the narrow column of rising air. ✗ To slow down · ✗ To see the airfield ·
   ✗ To make the propeller turn. Step 4.
4. Why carry water in the wings? ✔ To glide faster at the same angle. ✗ To cool the wings · ✗ For the pilot to drink ·
   ✗ To glide more steeply. Step 6.
5. On which side of a hill does the wind help? ✔ The side it blows against. ✗ The sheltered side · ✗ Both the same ·
   ✗ Only at the very bottom. Step 5.

Numeric: glide distance from 600, 900 or 1,200 m at a ratio of 30, 40 or 50.

## `seaplane`: How a seaplane leaves the water

**Drawing:** steps 1 to 4 the site's floatplane from the side, with the waterline, spray, and arrows for what carries it;
a small water-drag curve grows underneath with a dot at the present speed. Steps 5 and 6 the water bomber, cut open to
show its tanks filling.
**Words:** `float`, `hull-step`, `step-taxiing`, `scooping`, `amphibian`.

1. **Floating.** At rest, the floats push aside as much water as the whole aircraft weighs, just as a boat does. Walls
   inside divide each float, so one leak doesn't sink it.
2. **Pushing through.** With power on, the nose rises and the back of the floats digs in. This is the hardest part: the
   water drag climbs to a peak that pilots call the hump.
3. **On the step.** Past the hump, the water pushes the floats up, and they skim on their front part like a speedboat. A
   notch in the bottom, the step, lets the water break away cleanly, so the back part runs clear.
4. **Lifting off.** The faster it goes, the more the wings carry and the less the water has to hold. Small ripples help.
   On water as smooth as glass, pilots may lift one float out first to break its grip.
5. **Filling up on the move.** The water bomber touches down but doesn't stop. Skimming at about 130 km/h, it lowers two
   small scoops, and its own speed forces about 6 t of water into the tanks in some 12 seconds.
6. **Much heavier, still flying.** The aircraft gains about half a tonne every second, and the water drags it back. The
   pilots add power to hold the speed, raise the scoops and climb away to the fire.

**New glossary words:** `hump-speed`, `planing`.

### Go deeper

- **Equations:** floating: weight = ρ_w g × volume under water · share the wings carry ≈ (V ÷ V_lift-off)² at a fixed
  angle · drag of scooping F = ṁ V · height the speed can push water up: h = V² ÷ (2 g).
- **Worked example: a water bomber takes on 6,137 litres in 12 s at 130 km/h (36.1 m/s)**
  1. That is 511 kg every second.
  2. Bringing that water up to speed needs 511 × 36.1 = 18.5 kN, as much as the weight of about 1.9 t.
  3. The speed alone could push water up about 66 m, so filling a tank 2 m up needs no pump.
  4. At 36 m/s, 12 s is about 430 m. Published figures give about 410 m, so the two agree.
  5. An opening of only about 142 cm² would be enough, before losses: a square with 12 cm sides.
- **Words only:** tank tests of model hulls in the 1930s measured loads of about 4 to 5 times the drag at the hump, so it
  can be a quarter of the weight.
- **Calculator ("scoop"):** speed (90–160 km/h), water taken (1,000–8,000 litres), time (8–20 s). Results: kg per second,
  drag in kN, distance on the water, least size of the opening. Line under the results: "faster means a shorter time for
  the same opening, but the drag grows with the square of the speed".
- **Sources**
  - FAA, *Seaplane, Skiplane, and Float/Ski Equipped Helicopter Operations Handbook*, FAA-H-8083-23, chapter 4 (opened
    and read): the four phases and the hump on pages 4-10 and 4-11, glassy water at 4-15:
    `https://www.faa.gov/sites/faa.gov/files/regulations_policies/handbooks_manuals/aviation/seaplane_handbook/faa-h-8083-23-3.pdf`
    (40 MB, say so)
  - NACA TN 504 (1934), load ÷ resistance about 4.5 at the hump for one hull (opened and read):
    `https://ntrs.nasa.gov/api/citations/19930081263/downloads/19930081263.pdf`
  - Scooping, 6,137 litres in 12 s over about 410 m at 70 kt: checked 2026-12-24 on
    `https://www.airport-technology.com/projects/bombardier_415/` (tanks, scoops, 12 s) and
    `https://aerocorner.com/helicopter-airplane/Bombardier-415/87` (410 m at 70 kt). The maker's data sheet confirms the tank size, but calls itself confidential: don't link it.

### Why and how

1. What does the step do? ✔ Lets the water break away so the back of the float runs clear. ✗ Helps people climb aboard ·
   ✗ Holds the wheels · ✗ Makes the float heavier. Step 3.
2. When is the water drag highest? ✔ Just before the floats start to skim. ✗ At rest · ✗ At lift-off · ✗ In the air. Step 2.
3. Why is glassy water harder to leave? ✔ It clings to the floats, with no ripples to break the contact. ✗ It is colder ·
   ✗ It is deeper · ✗ It reflects the sun into the engine. Step 4.
4. What fills the water bomber's tanks? ✔ Its own speed, pushing water up the scoops. ✗ A big pump · ✗ Firefighters with
   hoses · ✗ Rain. Step 5.
5. Why do the pilots add power while scooping? ✔ The water taken aboard has to be brought up to the aircraft's speed.
   ✗ To cool the engines · ✗ To push the scoops down · ✗ To make waves. Step 6.

Numeric: the drag of scooping 400, 500 or 600 kg a second at 30, 35 or 40 m/s.

## How to build it

1. `tools/drawings/lesson_glider.py` and `lesson_seaplane.py`, starting from `lesson_heli.py`; ids at the end of `ORDER`.
2. `PHYS`: `soar(h, ld, v, wind, air)` and `scoop(v, kg, t)`, with checks in `deep.test.mjs`. Edges: rising air equal to the
   sink rate, a headwind as fast as the glider, no wind.
3. In `Main.dc.html`: `LESSON_N`, `LESSON_PIC`, `LESSON_GROUPS`, `PART_LESSON` (wing, variometer and ballast of the glider;
   floats, hull step, scoops and tanks), `flyLink` (`glider` → `glide`), one template each in `numQs()`.
   `PART_LESSON` matches by part name, so make sure "Wing" on other aircraft keeps its present link.
4. The `glide` exercise links to `forces` step 6 now. Leave that, and link from the lesson to the exercise.
5. Counts come from the data; check the README and the search texts for "12 lessons".
6. About 200–240 new strings to translate. Turkish uses "sen". The site already has Termik, Süzülme oranı, Variometre,
   Gövde basamağı, Basamakta taksi, Su alma. The DHMİ dictionary has only Planör (glider). New words for the user to check:
   yamaç kaldırması (ridge lift), çökme hızı (sink rate), direnç tepesi (hump), suda kayma (planing).

## Done means

- All tests pass, and every **check** mark above is settled: confirmed on a page that opens, or the claim is gone.
- Nothing missing in the Turkish, Dutch and German files.
- Each step looked at on a desktop and at 375 px, in English and in Turkish or German, and once with reduced motion.
