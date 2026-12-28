# Plan: "The story of flight", four new lessons

Status: session 1 (`balloon`, `firstwings`) shipped on 2026-12-28 (PR #98). Session 2 (`crossings`, `jetage`) shipped on 2026-12-28, from
the branch `story-of-flight-2`. In `crossings` the workshop became step 3 and the women pilots step 4, so the years run in order.
Not built: the link between the HÜRKUŞ page and `crossings` (the site has no such links yet).

Written on 2026-12-28. The site has 24 lessons; this adds 4, for 28 in all, in a seventh group on the lesson overview,
placed just before "The future of flight": **The story of flight**.

| Session | id | Title | Steps | Links to |
|---|---|---|---|---|
| 1 | `balloon` | Lighter than air | 6 | The four forces lesson |
| 1 | `firstwings` | The first wings | 6 | The lift, pitch/roll/yaw and glider lessons |
| 2 | `crossings` | Across the oceans | 6 | The navigation and seaplane lessons; the HÜRKUŞ page |
| 2 | `jetage` | The jet age | 6 | The jet engine, cabin air and faster than sound lessons |

Each session ends in one pull request. Each lesson gets what the others have: an animated drawing with captioned steps,
words to know, a Go deeper panel, five "Why and how" questions, a number question, four languages.

## Every lesson answers a question, not only a date

History as a list of dates is dull. Each lesson follows one problem and how people solved it:

- `balloon`: how do you rise without wings?
- `firstwings`: why did wings alone not work?
- `crossings`: how did a dangerous sport become a way to travel?
- `jetage`: how did flying become fast, high and safe?

**New: a time strip.** A thin line under the drawing, from 1780 to today, with a marker that moves with the steps. It is the
same strip in all four lessons, so the reader always sees where they are. Tapping it changes nothing in this first version.

## Rules for this group

The rules of `PLAN_NEXT_LESSONS.md` still hold: plain words first, original drawings, reduced motion shows each step's end
state, `deep.test.mjs` calculates every number again. Four extra rules:

1. **People are named, aircraft and makers are not.** History needs its people. This is an exception to the rule that
   lesson texts name no makers or types: say "the first jet airliner", not its name. KAAN-style names stay on aircraft pages.
2. **No portraits.** Real people are named in the text and never drawn with a likeness: small, plain figures only.
3. **"First" is a dangerous word.** Always say first *at what*: "first powered, controlled flight with a pilot". Where
   sources disagree, say so or leave the claim out.
4. **War in one calm sentence.** Two wars made aircraft develop faster. No weapons and no battle scenes.

## `balloon`: Lighter than air

**Drawing:** one hot-air balloon cut open to show warm and cool air as dots, closer together where it is cool. Step 2 is the
sky over a city in 1783, step 5 an airship beside a balloon, step 6 a modern balloon at sunrise.
**Words:** `buoyancy`, `envelope`, `burner`, `airship`, `ballast`. Check that each is free.

1. **Why a balloon rises.** Warm air spreads out, so the same space holds less of it. The balloon and the air inside weigh
   less than the cool air they push aside, and that cool air lifts them.
2. **Paris, 1783.** On 21 November two men, Pilâtre de Rozier and the Marquis d'Arlandes, flew over Paris in a balloon built
   by the Montgolfier brothers. A fire kept the air warm. They landed safely after about 25 minutes.
3. **Up and down.** Burn: the air gets warmer and the balloon climbs. Wait, or open a vent at the top: it comes down. The
   balloon is slow to answer, so the pilot must think ahead.
4. **Going with the wind.** A balloon cannot steer. But the wind often blows in different directions at different heights,
   so the pilot climbs or descends to find the right one.
5. **Airships: balloons with engines.** A long shape, a light gas, propellers and a rudder: now it could go where the crew
   wanted. Hydrogen lifts well but burns easily, so airships that carry people today use helium.
6. **Still flying.** Balloons carry people for fun and instruments high above the weather. The idea is the same as in 1783.

### Go deeper

- **Equations:** density ρ = p ÷ (R T) · lift = (ρ outside − ρ inside) × volume · everything must weigh less than that.
- **Worked example: a balloon of 2,200 m³ on a 10 °C morning, near sea level**
  1. The cool air outside weighs 1.25 kg for each cubic metre.
  2. At 100 °C, the air inside weighs 0.95 kg for each cubic metre.
  3. The difference, 0.30 kg, times 2,200 m³ lifts about 660 kg: balloon, basket, gas bottles and people together.
  4. At 80 °C it is only about 540 kg. On a hot day the difference shrinks as well, so balloons like cold mornings.
  5. Helium lifts about 1.07 kg for each cubic metre, over three times as much as this warm air.
- **Calculator ("balloon"):** volume 500–10,000 m³, outside −10 to 35 °C, inside 60–120 °C. Result: total mass it can lift.
  Edge: inside not warmer than outside gives "it stays on the ground".
- **Sources:** Smithsonian, "Sending humans aloft", and Guinness for the date, crew and place. Sources agree on about 25
  minutes. They give anything from 90 to 900 m for the height: **leave the height out**. A NASA page for the balloon
  equation (**check**).

### Why and how

1. Why does warm air lift a balloon? ✔ It weighs less than the same amount of space filled with cool air. ✗ Smoke pushes it
   up · ✗ Warm air has no weight · ✗ The fire works like a rocket. Step 1.
2. How does a balloon pilot choose a direction? ✔ By climbing or descending to another wind. ✗ With a rudder · ✗ By leaning
   out · ✗ By turning the burner. Step 4.
3. Why do balloons often fly early in the morning? ✔ The air is cool and calm. ✗ The sun is closer · ✗ The air is thinner ·
   ✗ Birds are asleep. Go deeper, and one sentence in step 6.
4. What can an airship do that a balloon can't? ✔ Steer. ✗ Rise · ✗ Carry people · ✗ Float. Step 5.
5. Why helium instead of hydrogen? ✔ It does not burn. ✗ It lifts more · ✗ It is heavier than air · ✗ It is warmer. Step 5.

Numeric: lift in kg for 1,000, 2,000 or 3,000 m³ at 0.3 kg per cubic metre.

## `firstwings`: The first wings

**Drawing:** a hillside. Steps 1 to 3 show a glider pilot hanging below curved wings of our own design; step 4 a small wind
tunnel cut open; steps 5 and 6 a two-winged aircraft with its three controls moving, over sand, with the four flights drawn
to scale beside a modern airliner.
**Words:** `wind-tunnel`, `biplane`, `wing-warping`, `camber` (check). `control-surfaces` exists.

1. **Dreams and legends.** People long tried to copy birds. In Istanbul they still tell of Hezârfen Ahmed Çelebi, who is said
   to have glided from the Galata Tower in the 1600s. Only one old book tells the story, so nobody knows how much is true.
2. **Stop flapping.** Around 1800 George Cayley saw that a machine need not flap like a bird. A fixed wing can lift, and
   something else can push. Aircraft still work that way.
3. **Learning by gliding.** In the 1890s Otto Lilienthal made about 2,000 flights in gliders he built himself. He steered by
   moving his body. In 1896 his glider stalled and he fell to his death. His notes helped those who came after him.
4. **Measuring instead of guessing.** The Wright brothers' gliders lifted less than they had calculated. So in 1901 they
   built a small wind tunnel and tested about 200 little wings. Then they knew which shapes worked.
5. **The missing piece: control.** Others looked for more power. The Wrights first learned to steer: nose up and down, wings
   left and right, nose left and right. Every aeroplane is still controlled about these three axes.
6. **17 December 1903.** Orville Wright flew 37 metres in 12 seconds: the first powered, controlled flight of an aeroplane
   with a pilot. That is shorter than many airliners are long. Later that day Wilbur flew 260 metres.

### Go deeper

- **Equations:** L = ½ ρ v² S C_L · airspeed = speed over the ground + headwind.
- **Worked example: about the size of the aircraft of 1903**
  1. With its pilot it weighs about 340 kg, and its wings measure about 47 m².
  2. The first flight covered 36.6 m in 12 s: only 3 m/s over the ground.
  3. But it flew into a strong wind of 27 mph, or 12 m/s, so the air met the wings at about 15 m/s.
  4. In cold, dense air (1.27 kg/m³) that needs a lift coefficient of about 0.5: quite ordinary for a curved wing.
  5. Without the wind, it would have needed a much longer run to take off.
- **Calculator ("first"):** mass 100–1,000 kg, wing area 10–60 m², airspeed 8–40 m/s. Result: the lift coefficient needed;
  above 1.5 it says "too slow to fly".
- **Sources:** NASA, "1901 wind tunnel tests"; US National Park Service, "The first flight"; German patent office (DPMA) on
  Lilienthal: up to 250 m in 1893; Science Museum Group on Cayley. **Check:** weight, wing area and wind of 1903 on a NASA or
  Smithsonian page, and the movable rudder of 1902.

### Why and how

1. What was Cayley's idea? ✔ A fixed wing lifts and something else pushes. ✗ Wings must flap · ✗ Use hot air · ✗ Fly without
   wings. Step 2.
2. How did Lilienthal steer? ✔ By moving his body. ✗ With a rudder pedal · ✗ With an engine · ✗ He could not turn at all.
   Step 3.
3. Why did the Wrights build a wind tunnel? ✔ Their gliders lifted less than calculated. ✗ To cool the engine · ✗ To dry the
   wings · ✗ To make wind for take-off. Step 4.
4. What did they work on before power? ✔ Control. ✗ Comfort · ✗ Speed · ✗ Paint. Step 5.
5. Why did the headwind help? ✔ The air already flowed over the wings. ✗ It pushed from behind · ✗ It made the aircraft
   lighter · ✗ It cooled the pilot. Go deeper, and one sentence in step 6.

Numeric: average speed over the ground from distance and time.

## `crossings`: Across the oceans

**Drawing:** a map of the Atlantic with a small aircraft of our own design moving along it; cut open in step 2 to show that
most of its space is fuel. Step 4 is a wooden workshop with an aircraft being built, step 5 a small airliner at a grass field.
**Words:** `dead-reckoning` (check whether the navigation lesson has it), `monoplane`, `airmail`, `flying-boat`.

1. **From show to transport.** In 1914 a flying boat began to carry one passenger at a time across a bay in Florida. The trip
   took 23 minutes. It was the first aeroplane service with a timetable, and it lasted only four months.
2. **Over the Atlantic.** In 1919 John Alcock and Arthur Brown flew from Newfoundland to Ireland without stopping, in about
   16 hours. In 1927 Charles Lindbergh flew alone from New York to Paris in 33 and a half hours.
3. **Women in the cockpit.** Raymonde de Laroche received a pilot's licence in 1910, the first woman to do so. Amelia Earhart
   crossed the Atlantic alone in 1932. Bedriye Tahir Gökmen learned to fly in Türkiye in the early 1930s.
4. **Building at home.** Vecihi Hürkuş built an aircraft in İzmir and flew it on 28 January 1925. No one there was able to
   check it, so he flew without permission. In 1930 he built the next one in a rented timber workshop in Istanbul.
5. **Metal, engines, radio.** Smooth metal wings replaced wood and cloth. Wheels folded away, and radio helped crews to find
   the way in cloud. Two wars also made aircraft develop much faster.
6. **Flying above the weather.** Around 1940 the first airliner with a pressurised cabin entered service. Now passengers could
   breathe easily higher up, where the air is smoother.

### Go deeper

- **Equations:** range = ground speed × fuel ÷ fuel per hour · ground speed = airspeed − headwind.
- **Worked example: New York to Paris, 1927**
  1. About 5,810 km in 33.5 hours: 173 km/h on average.
  2. An aircraft with 1,700 litres that burns 45 litres an hour can stay up for almost 38 hours.
  3. At 173 km/h that is about 6,500 km: some 700 km to spare.
  4. A headwind of 20 km/h takes away about 750 km. Then the fuel would not quite have been enough.
  (1,700 and 45 litres are example values; **check** against the Smithsonian page and use the real ones if they are given.)
- **Calculator ("ocean"):** airspeed 100–900 km/h, wind −100 to 100 km/h, fuel, fuel per hour. Result: hours, distance and
  whether it reaches 5,810 km.
- **Sources:** IATA, "Flying 100 years" (1914); Smithsonian (1927); Britannica (1919); TÜBİTAK Bilim Genç on Hürkuş, 1925.
- **Leave out or word with care**
  - Gökmen's licence: some sources say 1933, others that it was never approved. The step says only that she learned to fly.
    Don't call Sabiha Gökçen the first Turkish woman pilot.
  - The 1930 aircraft: 16 or 27 September. Give only the year.
  - Pressurised airliner: 1939 or 1940, so "around 1940".

### Why and how

1. What was the main load on the first ocean flights? ✔ Fuel. ✗ Passengers · ✗ Food · ✗ Water. Step 2.
2. Why did Hürkuş fly without permission in 1925? ✔ No one there was able to check his aircraft. ✗ He had no engine · ✗ He
   forgot to ask · ✗ Flying was forbidden. Step 4.
3. What does a headwind do? ✔ It shortens the distance you can fly. ✗ It saves fuel · ✗ Nothing · ✗ It lifts the aircraft.
   Go deeper, and one sentence in step 2.
4. Why pressurise the cabin? ✔ To breathe easily high up. ✗ To make the aircraft lighter · ✗ To keep out noise · ✗ To carry
   more fuel. Step 6.
5. Why did metal replace wood and cloth? ✔ It made strong, smooth wings. ✗ It is lighter than cloth · ✗ It floats · ✗ It
   needs no engine. Step 5.

Numeric: distance from speed and hours.

## `jetage`: The jet age

**Drawing:** the site's own airliners. Step 1 an early jet cut open; step 3 a cabin wall with a square and a rounded window and
the stress shown by colour; step 4 the double-decker beside a small airliner; step 5 a slender supersonic aircraft from the
sonic lesson; step 6 today's flight deck and a control centre.
**Words:** `metal-fatigue`, `hub` (exists), `turbojet`, `black-box` (`flight recorders` exists).

1. **A new kind of engine.** In the 1930s Frank Whittle in Britain and Hans von Ohain in Germany each worked on a jet engine
   without knowing of the other. The first jet aircraft flew in Germany on 27 August 1939; the British one followed in 1941.
2. **Jets for passengers.** On 2 May 1952 the first jet airliner began to carry passengers. It flew higher, faster and more
   smoothly than aircraft with propellers.
3. **A hard lesson.** In 1954 two of these airliners broke up in the air. Investigators tested a whole cabin in a water tank and
   found the cause: filling it with air again and again had cracked the metal. Everyone could learn from the report.
4. **Flying for many more people.** Around 1970 much larger airliners with two aisles arrived. More seats and quieter engines
   that used less fuel made tickets cheaper.
5. **Faster than sound, then back.** From 1976 to 2003 passengers could cross the Atlantic at twice the speed of sound in about
   three and a half hours. It was loud, thirsty and expensive, so few people could use it.
6. **Safer by learning.** In 2025 airlines carried almost five billion passengers. Over the last five years there was one fatal
   accident in about 5.6 million flights. Each accident is studied, so that it does not happen again.

### Go deeper

- **Equations:** stress in a round cabin wall = pressure × radius ÷ thickness · at the corner of an opening it is several times
  higher.
- **Worked example: a cabin wall**
  1. The cabin holds 57 kPa more than the air outside. Its radius is 1.55 m and its skin 0.9 mm thick.
  2. The stress in the skin is about 98 MPa. A good aluminium alloy breaks at over 400 MPa, so it looks safe.
  3. Near a hole or a sharp corner the stress can be three times higher: almost 300 MPa.
  4. One flight does no harm. But every flight stretches the skin again, and a tiny crack can grow each time.
  5. That is why windows have round corners, and why whole aircraft are now tested for many more flights than they will make.
  (Example values, not those of one aircraft.)
- **Calculator ("skin"):** pressure 30–70 kPa, radius 1–3.5 m, thickness 0.8–3 mm, stress factor 1–4. Result: stress in MPa.
- **Sources:** FAA, "Lessons learned", accident G-ALYV and the pages linked there; IATA Safety Report for 2025, published 9 March
  2026: 5.6 million flights is the average for 2021–2025. **Check** on the official report: the water tank, the cause, and where
  the first crack was. Popular accounts say "square windows"; experts disagree on the details, so the step says only that the
  metal cracked.
- The figures of step 6 get the note "Checked December 2026" and belong in the yearly check with "Where are we now?".

### Why and how

1. Who invented the jet engine? ✔ Two people, each on his own. ✗ The Wright brothers · ✗ Lilienthal · ✗ An airline. Step 1.
2. What made the first jet airliners break? ✔ Cracks that grew with each flight. ✗ Lightning · ✗ Too many passengers · ✗ Empty
   tanks. Step 3.
3. Why do cabin windows have round corners? ✔ Sharp corners gather stress. ✗ For a better view · ✗ To save glass · ✗ To keep
   out the cold. Go deeper, and one sentence in step 3.
4. What made flying cheaper? ✔ More seats and engines that use less fuel. ✗ Flying lower · ✗ Fewer airports · ✗ Smaller
   windows. Step 4.
5. Why did supersonic travel end? ✔ It was loud, thirsty and expensive. ✗ It was too slow · ✗ It could not land · ✗ Nobody
   liked the colour. Step 5.

Numeric: hours for 5,600 km at 700, 800 or 1,400 km/h.

## How to build it

1. `tools/drawings/lesson_<id>.py` for each. Start `balloon` from `lesson_weather.py` (skies), `firstwings` from
   `lesson_glider.py`, `crossings` from `lesson_nav.py` (map), `jetage` from `lesson_press.py` (cabin wall). The time strip goes
   into `lessonkit.py`, so there is one of it. New ids at the end of `ORDER`.
2. `PHYS`: `balloon`, `firstcl`, `ocean`, `skin`, with every number above in `deep.test.mjs`. Edges: air inside no warmer than
   outside, a headwind as fast as the aircraft, no speed.
3. In `Main.dc.html`: `LESSON_N`, `LESSON_PIC`, `LESSON_GROUPS` (new group before the future), one template each in `numQs()`.
   `flyLink`: `firstwings` → the glider in Let's fly!. Link the HÜRKUŞ page and `crossings` to each other.
4. Replace "24" by "28" wherever lessons are counted by hand (README, search texts).
5. About 230 new strings a session. New Turkish words for the user to check: sıcak hava balonu, zeplin or hava gemisi, kaldırma
   kuvveti, rüzgâr tüneli, çift kanatlı, metal yorulması, uçan tekne. Look in the DHMİ dictionary first.

## Later, only if wanted

- A page with one long timeline, built from the same strip, with a link to each lesson and aircraft.
- A hot-air balloon in Let's fly!: one control, the burner. Calm, easy, and good for children.
- The 1903 aircraft in Aircraft anatomy, in 2D and 3D.

## Done means

- All tests pass, and every **check** mark above is settled: confirmed on a page that opens, or the claim is gone.
- Every date is found in two sources, or one official one.
- Nothing missing in the Turkish, Dutch and German files.
- Each step looked at on a desktop and at 375 px, in English and in Turkish or German, and once with reduced motion.
