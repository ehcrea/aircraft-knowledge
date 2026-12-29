# Plan: "How aircraft are made", four new lessons

Status: written on 2026-12-29. Session 1 (`materials`, `assembly`) built on 2026-12-29; session 2 (`testing`, `care`) built on 2026-12-29. Both sessions done.

Changed while building: the rods use breaking strengths, not yield strengths, so the masses differ from the ones below: aluminium 460 MPa 0.60 kg, steel 990 MPa 0.79 kg, titanium 950 MPa 0.47 kg, carbon fibre 600 MPa 0.27 kg. The text says "thousands" of rivets, because no source for an exact number could be opened.

The site has 28 lessons; this adds 4, for 32 in all, in a new group on the lesson overview, placed right after "The machine":
**How aircraft are made**.

| Session | id | Title | Steps | Links to |
|---|---|---|---|---|
| 1 | `materials` | What aircraft are made of | 6 | The lift lesson; the fuselage section page |
| 1 | `assembly` | From parts to aircraft | 6 | The fuselage section page; Aircraft anatomy |
| 2 | `testing` | Tested to the limit | 6 | The four forces, ice and jet age lessons |
| 2 | `care` | Looked after for life | 6 | The red tags, backup systems and jet age lessons |

Each session ends in one pull request. Each lesson gets what the others have: an animated drawing with captioned steps, words
to know, a Go deeper panel, five "Why and how" questions, a number question, four languages.

## One question for each lesson

- `materials`: how can something be strong and light at the same time?
- `assembly`: how do millions of parts become one aircraft?
- `testing`: how do you know it is strong enough before anyone flies in it?
- `care`: how does it stay safe for 25 years?

## Rules for this group

The rules of `PLAN_NEXT_LESSONS.md` still hold: plain words first, original drawings, reduced motion shows each step's end state,
`deep.test.mjs` calculates every number again. Four extra rules:

1. **No makers or types**, also not where a number comes from one aircraft: "one large airliner was tested for ...". The source list
   in Go deeper may link to a maker's page.
2. **Tests are calm.** A wing bends a lot and that is the point; no wreckage, no injured people. The bird test is described in words
   and the drawing shows a plain round test body, not an animal.
3. **Say whose rule it is.** Numbers from the rules are for large airliners. Small aircraft have other rules.
4. **Don't repeat.** The story of the first jet airliner is in `jetage` and stress in the cabin wall too: link, don't retell. Its
   calculator `skin` stays there.

## `materials`: What aircraft are made of

**Drawing:** the site's narrow-body in half cutaway, parts coloured by material. Steps 2 to 5 zoom in: a wing box opening up, a
sheet with stiffeners bending less than one without, layers of fibre laid down one by one, an autoclave cut open.
**Words:** `aluminium`, `titanium`, `carbon-fibre`, `spar`, `rib`, `autoclave` (all free). `composite`, `skin`, `stringers`, `frame` and the
wing box exist.

1. **Light and strong.** Every kilogram must be lifted on every flight. So the question is not only how strong a material is, but how
   strong for its weight.
2. **Mostly empty.** A wing is a hollow box: long spars, ribs across, and a thin skin. The skin helps to carry the load, and the space
   inside holds the fuel.
3. **Thin, but stiff.** A thin sheet buckles easily. Long stiffeners on the inside stop that, like the folds in cardboard.
4. **The right metal in the right place.** Aluminium is light and easy to shape. Steel carries the hard blows in the landing gear.
   Titanium stays strong where it is hot, near the engines.
5. **Layers of carbon.** Thin sheets of carbon fibre with resin are laid on top of each other, each in its own direction. Heat and
   pressure in a large oven, an autoclave, turn them into one hard piece.
6. **A mix.** In the newest large airliners about half of the structure's weight is composite. Older ones are mostly aluminium. No
   material is best everywhere.

### Go deeper

- **Equations:** area = force ÷ strength · mass = density × area × length · specific strength = strength ÷ density.
- **Worked example: a rod of 1 m that must carry 100 kN, about the weight of 10 tonnes**
  1. Aluminium (325 MPa, 2,780 kg/m³): 308 mm², so 0.86 kg.
  2. High-strength steel (1,100 MPa, 7,850 kg/m³): 91 mm², so 0.71 kg. Thinner, but hardly lighter.
  3. Titanium (880 MPa, 4,430 kg/m³): 114 mm², so 0.50 kg.
  4. Carbon fibre with layers in several directions (600 MPa, 1,600 kg/m³): 167 mm², so 0.27 kg.
  5. But this is only a pull in one direction. Blows, heat, holes and price count as well, and that is why aircraft are a mix.
- **Calculator ("rod"):** force 10–1,000 kN, length 0.5–5 m, material (4). Result: area and mass, beside the aluminium one.
- **Sources:** Airbus, "Composites": more than half of the structure of its newest wide-body. Hexcel data sheet 8552: cured at 180 °C,
  about 7 bar, 2 hours. **Check:** the four strengths on open data pages (the carbon value is the least certain; say "about"), and
  "half of the weight", since the Airbus text says "structure".

### Why and how

1. What matters most for an aircraft material? ✔ Strength for its weight. ✗ Its colour · ✗ That it is heavy · ✗ That it is cheap. Step 1.
2. Why does thin skin have stiffeners? ✔ So that it does not buckle. ✗ To hold the paint · ✗ To keep fuel warm · ✗ For looks. Step 3.
3. Where is titanium useful? ✔ In hot places near the engines. ✗ In the seats · ✗ In the windows · ✗ In the tyres. Step 4.
4. Why do carbon layers point in different directions? ✔ Fibres are strong only along their length. ✗ To look better · ✗ To save resin ·
   ✗ So that water can run off. Step 5 (add this sentence to the step).
5. What does an autoclave do? ✔ It hardens the layers with heat and pressure. ✗ It paints them · ✗ It cuts them · ✗ It weighs them. Step 5.

Numeric: mass of a rod from area, length and density.

## `assembly`: From parts to aircraft

**Drawing:** a hall seen from the side. The sections arrive, slide together and gain wings, tail, wheels and engines; a round joint and
a rivet are shown large. Our own shapes, plain halls, no logos. People are small plain figures in working clothes.
**Words:** `rivet`, `jig`, `final-assembly`, `sealant` (all free).

1. **Millions of pieces.** An airliner has millions of parts, down to the smallest rivet, made in many places and by many companies. Each
   one has a number, so people can trace where it came from.
2. **Big sections first.** Factories build whole sections: nose, middle, tail and wings. Pipes and wires are already inside when a
   section leaves by lorry, ship or cargo aircraft.
3. **Held in exactly the right place.** A jig holds the sections still. Lasers measure where they are, and jacks move them until they fit.
4. **Joined for good.** Holes are drilled through both parts, sealant goes between them, and rivets hold them together. Joining the wings
   to the body takes thousands of them.
5. **It becomes an aircraft.** Tail, landing gear and engines follow, then the seats and the cabin. At each station the same work is done
   on every aircraft.
6. **Switched on and checked.** Power on: controls, lights and wheels are tried on the ground. Then it is painted, weighed and flown for
   the first time before the airline gets it.

### Go deeper

- **Equations:** load on a joint = pressure × radius (for each metre) · one rivet carries = shear strength × π d² ÷ 4 · number = load × 1.5 ÷
  one rivet.
- **Worked example: a lengthwise joint in a cabin**
  1. The cabin holds 57 kPa more than outside and its radius is 2 m. Each metre of the joint is pulled with 114 kN.
  2. An aluminium rivet of 4.8 mm has an area of 18.1 mm². At 180 MPa it carries about 3.3 kN.
  3. That needs 35 rivets for each metre, and 53 with the safety factor of 1.5.
  4. Real joints have more rivets, in several rows, so that each one works less hard flight after flight.
- **Calculator ("rivet"):** pressure 30–70 kPa, radius 1–3.5 m, rivet 3.2–6.4 mm. Result: rivets for each metre.
- **Sources:** Airbus, "Production": millions of pieces, five sections, about 80% made by suppliers. Aerospace Manufacturing and Design
  on one long narrow-body: over 3,000 rivets between front and rear, about 2,400 for the wings (**check**, seen as a search result).
- **Leave out:** how many days it takes. Sources say anything from one week to one month.

### Why and how

1. Why build in large sections? ✔ Many teams can work at the same time. ✗ Halls are always small · ✗ It makes the aircraft lighter ·
   ✗ The rules forbid anything else. Step 2 (add this sentence).
2. What does a jig do? ✔ It holds parts exactly in place. ✗ It lifts the pilot · ✗ It mixes paint · ✗ It starts the engines. Step 3.
3. Why put sealant in a joint? ✔ To keep air, fuel and water where they belong. ✗ To make it shiny · ✗ To make it heavier · ✗ To make it
   bend. Step 4 (add).
4. Why does every part have a number? ✔ So that people can trace it. ✗ To count passengers · ✗ For decoration · ✗ To set the price. Step 1.
5. Why weigh the finished aircraft? ✔ The crew must know its weight and balance. ✗ To sell it by the kilo · ✗ To test the floor · ✗ To
   choose the paint. Step 6 (add).

Numeric: number of rivets from load and load for each rivet.

## `testing`: Tested to the limit

**Drawing:** a test hall with the whole aircraft in a frame. Step 2 bends the wing slowly, with a scale beside it; step 3 has a counter of
flights; step 4 a runway with a shallow pool of water; step 5 slides in the dark; step 6 the test aircraft in flight.
**Words:** `limit-load`, `ultimate-load`, `safety-factor`, `prototype`, `type-certificate` (all free). `metal-fatigue`, `wind-tunnel` exist.

1. **First on a computer, then small.** Engineers calculate the aircraft and try models in a wind tunnel. Then they test pieces, then
   whole wings. A mistake found early is a small mistake.
2. **Bending the wing.** In a hall, jacks pull the wing up as hard as the worst moment expected in service, and then half as hard again.
   It must hold that for at least three seconds.
3. **A lifetime in a few years.** Another airframe never flies. Machines push, pull and fill it with air as if it flew again and again,
   for several times as many flights as it will ever make.
4. **Heat, frost, water, birds.** Test aircraft stand in great heat and hard frost, and race through a pool on the runway. After hitting a
   bird, an airliner must still be able to land safely.
5. **Everybody out in 90 seconds.** A full cabin must be empty within 90 seconds, in the dark and with only half of the exits. Nobody
   knows beforehand which ones will open.
6. **Then in the air.** Test pilots begin gently and go a little further each time. Only when the authority is satisfied does the
   type get its certificate, and may airlines carry passengers with it.

### Go deeper

- **Equations:** limit load = mass × g × load factor · ultimate load = 1.5 × limit load.
- **Worked example: an airliner of 70 tonnes**
  1. In level flight the wings carry its weight: about 687 kN.
  2. The rules say it must stand at least 2.5 times that in a hard pull-up: 1,717 kN. That is the limit load.
  3. Times 1.5 is the ultimate load: 2,575 kN, like carrying 263 tonnes.
  4. In normal flight the load rarely gets far above 1 g, so there is much to spare.
- **Calculator ("ultimate"):** mass 1–560 t, load factor 1–4, safety factor 1–2. Result: limit and ultimate load in kN and tonnes.
- **Sources (opened):** the US rules for large airliners, 14 CFR 25.305 (three seconds), 25.571 (4-pound bird, full-scale fatigue
  test), 25.631 (8-pound bird for the tail), 25.803 and appendix J (90 seconds). Boeing on the 777: 150% of the highest expected load;
  120,000 cycles, three times the design life. Airbus: three design lifetimes, five test aircraft and over 2,600 flight hours for one type.
- **Check:** 25.303 (1.5) and 25.337 (2.5) on their own pages, and the darkness in appendix J.
- **Leave out:** the story that one wing broke at exactly 154%. It could not be traced to an official document.

### Why and how

1. How much more than the worst expected load must a wing carry? ✔ Half as much again. ✗ Nothing more · ✗ Ten times · ✗ A hundred times.
   Step 2.
2. Why test one airframe for so many flights? ✔ To find where cracks could begin before they do in service. ✗ To train pilots · ✗ To
   use up old parts · ✗ To warm the hall. Step 3 (add).
3. Why race through water? ✔ To see that the engines keep running in spray. ✗ To wash it · ✗ To cool the tyres · ✗ To see if it floats.
   Step 4 (add).
4. Why are only half of the exits used? ✔ In a real emergency some may be blocked. ✗ To save slides · ✗ The others are painted · ✗ To
   make it take longer. Step 5 (add).
5. How do test pilots explore a new aircraft? ✔ Little by little. ✗ At full speed on the first day · ✗ Only at night · ✗ With
   passengers on board. Step 6.

Numeric: ultimate load from mass and load factor.

## `care`: Looked after for life

**Drawing:** the same airliner through the years: at the gate at night, in a hangar with open panels, taken apart, and at the end in a
yard where its parts are sorted. Step 4 is a large view of a probe moving over metal with a hidden crack and the echo on a screen.
**Words:** `inspection`, `corrosion`, `ultrasonic-testing`, `airworthiness`, `maintenance-check` (all free).

1. **Before every flight.** A walk around the aircraft: tyres, wings, engines, leaks. Anything wrong is written down and dealt with
   before it leaves.
2. **Small and large checks.** Every few hundred flight hours there is a short check, often at night. Every two years or so the
   aircraft goes into a hangar for days or weeks.
3. **Taken apart.** After some years it gets its largest check. Seats, panels and floors come out, so that people can look at
   places nobody normally sees.
4. **Seeing inside metal.** A probe sends sound into the metal. If there is a crack, an echo comes back too early. Other probes use
   magnetism and electricity. Nothing has to be cut open.
5. **Learning together.** If a fault turns up in one aircraft, the maker and the authority warn everyone who flies that type. They say
   what to check, and by when.
6. **And at the end.** Passenger aircraft usually retire after about 25 years. Engines and other good parts fly on in other aircraft, and
   most of the metal is melted and used again.

### Go deeper

- **Equations:** depth = speed of sound × time ÷ 2 · flights in a life = flights a day × 365 × years.
- **Worked example: looking for a crack with sound**
  1. In aluminium, sound travels at about 6,300 m/s: over 18 times as fast as in air.
  2. The plate is 25 mm thick. The echo from the back returns after 7.9 millionths of a second.
  3. An extra echo comes after only 4 millionths of a second. There and back is 25.2 mm.
  4. So something is hidden 12.6 mm below the surface.
- **Calculator ("echo"):** material (aluminium, titanium, steel), time 0.5–20 µs. Result: depth; and beside it a second one, flights in
  a life from flights a day and years (5 a day for 25 years: 45,625).
- **Sources:** Hong Kong Polytechnic University, "Finding cracks" (opened: sound, eddy currents, "no method finds everything"). Intervals
  differ by type and airline; the steps say "every few hundred hours", "two years or so" and "some years". They rest on Wikipedia for
  now: **find a better source**, SKYbrary or a maker. Retirement at about 25 years: ICAO Environmental Report 2019 and EASA (**check**: both
  seen as search results only, their pages did not open here). Recycled share of 85 to 90%: claims by projects and industry, so the
  step says "most of the metal".

### Why and how

1. Why are panels and floors taken out? ✔ To look at hidden places. ✗ To make it lighter · ✗ To change the colour · ✗ To sell them.
   Step 3.
2. What does an echo that comes too early mean? ✔ There is something inside the metal. ✗ The metal is too thick · ✗ The probe is cold ·
   ✗ All is well. Step 4.
3. What happens if a fault is found in one aircraft? ✔ Everyone who flies that type is told. ✗ It is kept secret · ✗ All aircraft are
   scrapped · ✗ Nothing. Step 5.
4. What decides when a check is due? ✔ Hours, flights and time. ✗ The weather · ✗ The number of passengers · ✗ The colour. Step 2 (add).
5. What happens to good parts of an old aircraft? ✔ They are used in other aircraft. ✗ They are buried · ✗ They are painted over · ✗ They
   are thrown into the sea. Step 6.

Numeric: depth from the time of an echo.

## How to build it

1. `tools/drawings/lesson_<id>.py` for each. Start `materials` from `lesson_press.py` and `wbsection.py`, `assembly` from `lesson_tags.py` (aircraft on
   the ground), `testing` from `lesson_jetage.py`, `care` from `lesson_tags.py` and `lesson_backup.py`. New ids at the end of `ORDER`.
2. `PHYS`: `rod`, `rivet`, `ultimate`, `echo`, with every number above in `deep.test.mjs`. Edges: no force, no pressure, a load factor below 1,
   an echo from the back wall.
3. In `Main.dc.html`: `LESSON_N`, `LESSON_PIC`, `LESSON_GROUPS` (new group after "The machine"), one template each in `numQs()`.
4. Replace "28" by "32" wherever lessons are counted by hand (home page, README, search texts).
5. About 230 new strings a session. Turkish words for the user to check: perçin (rivet), montaj kalıbı (jig), son montaj, sızdırmazlık macunu,
   otoklav, tip sertifikası, uçuşa elverişlilik, ultrasonik muayene, korozyon, bakım. "Kaplama" (skin), "posta" (frame) and
   "metal yorulması" are in use already. Look in the DHMİ dictionary first.

## Later, only if wanted

- A link from every aircraft page to `materials`, with what that aircraft is made of.
- The site's 3D models could show the build order, part by part ("Build it").
- People in aviation: the engineers, mechanics and inspectors of these four lessons.

## Done means

- All tests pass, and every **check** mark above is settled: confirmed on a page that opens, or the claim is gone.
- Nothing missing in the Turkish, Dutch and German files.
- Each step looked at on a desktop and at 375 px, in English and in Turkish or German, and once with reduced motion.
