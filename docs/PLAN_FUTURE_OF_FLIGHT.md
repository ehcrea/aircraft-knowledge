# Plan: "The future of flight", four new lessons

Status: session 1 (energy, drone, the "Where are we now?" box) built 2026-12-27. Session 2 (autonomy, air taxis) still to do.

Written on 2026-12-27. The site has 20 lessons; this adds 4, for 24 in all, in a sixth group on the
lesson overview: **The future of flight**.

| Session | id | Title | Steps | Links to |
|---|---|---|---|---|
| 1 | `energy` | New energy for flight | 6 | The jet engine and four forces lessons |
| 1 | `drone` | How a drone flies | 6 | The helicopter lesson; hovering in Let's fly! |
| 2 | `autonomy` | Flying without a pilot on board | 6 | The air traffic control and backup systems lessons |
| 2 | `airtaxi` | Air taxis | 6 | The helicopter lesson; the tiltrotor page |

Each session ends in one pull request. Session 1 comes first because its physics is settled and its drawings are the most
striking. Each lesson gets what the others have: an animated drawing with captioned steps, words to know, a Go deeper
panel, five "Why and how" questions, a number question, four languages.

The rules of `PLAN_NEXT_LESSONS.md` still hold: plain words first, formulas only in Go deeper, original drawings with no
makers or types, reduced motion shows each step's end state, and `deep.test.mjs` calculates every number again.

## Keeping it honest

This subject ages faster than the rest of the site, so it gets three extra rules:

1. **Physics in the steps, news in one place.** The six steps say only what stays true. What is happening now goes into a
   small "Where are we now?" box under the steps, dated "Checked December 2026", so one text can be updated.
2. **Three labels:** *Flying today*, *Being tested*, *Still an idea*. Text and shape as well as colour.
3. **No promised dates, no company names.** Targets in this field have slipped many times.

| Idea | Label | What the box may say (December 2026) |
|---|---|---|
| Small battery trainer | Flying today | Certified in Europe since 2020; about 50 minutes plus a reserve |
| Solar aircraft | Flying today, very light loads | One without crew stayed up for 67 days in 2025; one with a pilot flew almost 5 days without landing in 2015 |
| Hydrogen aircraft | Being tested | A small aircraft with people on board flew on liquid hydrogen for over 3 hours in 2023 |
| Hydrogen airliner | Still an idea | Parts are being tested on the ground |
| Drones | Flying today | Filming, inspection, farming, deliveries in some places |
| Air taxis | Being tested | No American type certificate yet. China has approved one without a pilot; reports differ on whether ticket sales have begun, so don't claim it |

Check this table again on the day each lesson is built.

## `energy`: New energy for flight

**Drawing:** a balance and a row of tanks in step 1; the site's airliner cut open in steps 2 to 4, with the tanks or
batteries drawn to scale; a very long-winged solar aircraft over a day and a night in step 5; a map with short, middle and
long routes in step 6.
**Words:** `energy-density`, `fuel-cell`, `liquid-hydrogen`, `saf`, `solar-cell`.

1. **Jet fuel is hard to beat.** It packs a lot of energy into little weight and little space. It also gets lighter to
   carry: it burns away during the flight. But burning it adds carbon dioxide to the air.
2. **Batteries: clean but heavy.** A battery holds nearly 50 times less energy than the same weight of jet fuel. Electric
   motors waste much less of it, but the gap stays large, and an empty battery weighs as much as a full one.
3. **Hydrogen: light but bulky.** A kilogram holds almost three times the energy of a kilogram of jet fuel. Even as a
   liquid at −253 °C it needs about four times the space, so the thick, round tanks would take room in the fuselage.
4. **Two ways to use hydrogen.** Burn it in a changed jet engine, or feed it to a fuel cell, which makes electricity for
   motors and leaves water. Neither makes carbon dioxide in flight. How clean it is overall depends on how the hydrogen is
   made.
5. **Flying on sunlight.** Solar cells charge batteries by day for the night. The sun gives little power for each square
   metre, so a solar aircraft is huge, very light and slow, and carries almost nothing.
6. **The right energy for each journey.** Batteries suit short hops. Hydrogen may suit longer ones. Long flights will need
   liquid fuel for a long time, and it can also be made from waste or from captured carbon dioxide.

### Go deeper

- **Equations:** energy = mass × specific energy · volume = mass ÷ density · battery range
  R = e η (L/D) (m_battery ÷ m) ÷ g · solar power = sunlight × area × efficiency.
- **Worked example: 5 tonnes of jet fuel on a short flight**
  1. Jet fuel holds 43 MJ/kg: 5 t is 215 GJ, in about 6.3 m³.
  2. The same energy as hydrogen (120 MJ/kg) weighs only 1.8 t, but as a liquid (71 kg/m³) fills about 25 m³. The tank
     itself adds weight.
  3. A jet engine turns about 35% into useful work: 75 GJ. A battery drive manages about 85%, so it needs 89 GJ.
  4. At 250 Wh/kg (0.9 MJ/kg) that is a battery of about 98 t, more than the whole aircraft.
  5. An airliner's 120 m² of wing, covered in cells at noon, gives about 28 kW. Cruise needs about 9 MW: some 330 times more.
- **Calculator ("range"):** battery 150–600 Wh/kg, share of the weight 10–50%, glide ratio 10–30, efficiency 60–90%.
  Result: distance in still air without a reserve. 250 Wh/kg, 30%, 18 and 75% give about 370 km. Line beneath: "a real
  flight must keep a reserve, so it is shorter".
- **Words only:** water vapour and trails in the sky; nitrogen oxides when hydrogen burns; batteries lose capacity with age.
- **Sources**
  - 120 and 43 MJ/kg, 8.9 and 35 MJ/L: `https://arxiv.org/pdf/2412.15137`, page 3 (opened and read). A preprint: look for
    an agency page to cite beside it (**check**).
  - 250 Wh/kg and 12,000 Wh/kg: ICCT, July 2022, `https://theicct.org/aviation-global-expecting-electric-jul22/`. Seen in
    search results only; the page refuses automated reading (**check** in a browser).
  - The efficiencies, 35% and 85%, are round figures of ours (**check** against one source).

### Why and how

1. Why do long flights not use batteries? ✔ They would be far too heavy. ✗ They work only on the ground · ✗ Electric motors
   are too weak · ✗ They are too loud. Step 2.
2. What is hard about hydrogen? ✔ It takes a lot of space, even as a very cold liquid. ✗ It is heavier than jet fuel ·
   ✗ It holds no energy · ✗ It freezes the wings. Step 3.
3. What comes out of a hydrogen fuel cell? ✔ Water. ✗ Carbon dioxide · ✗ Smoke · ✗ Jet fuel. Step 4.
4. Why are solar aircraft so large and light? ✔ Sunlight gives little power per square metre. ✗ To carry more people ·
   ✗ To fly faster · ✗ To make shade. Step 5.
5. Why does burning fuel help an aircraft fly further? ✔ The aircraft gets lighter on the way. ✗ It gets warmer ·
   ✗ The wings grow · ✗ It gets heavier. Step 1.

Numeric: the space for 1, 2 or 3 t of liquid hydrogen at 71 kg/m³.

## `drone`: How a drone flies

**Drawing:** one four-rotor drone of our own design, seen at an angle. Each rotor carries an arrow for its thrust and a ring
for its direction and speed; they grow and shrink as the drone moves. Step 5 opens the body and shows the sensors.
**Words:** `quadcopter`, `flight-controller`, `gyroscope`, `yaw` (exists), `return-to-home`.

1. **Four rotors, few moving parts.** Each rotor has fixed blades straight on an electric motor. There is no rudder, no
   aileron and no swashplate. The drone does everything by changing the speed of its motors.
2. **Up, down and hover.** All four faster: it climbs. All four slower: it sinks. In a hover, together they push up with
   exactly the drone's weight.
3. **Moving forward.** The back rotors speed up and the front ones slow down. The drone tilts, and part of the thrust now
   pulls it forward. To stop, it tilts the other way.
4. **Turning on the spot.** Two rotors turn clockwise and two the other way, so their twisting effects cancel out. Speed up
   one pair and slow the other: the drone turns, but stays at the same height.
5. **A computer that never rests.** A drone can't balance by itself. Tiny sensors feel every tilt, and the computer corrects
   the motors hundreds of times a second. The pilot only says where to go.
6. **Fly it safely.** Keep it in sight, stay low and away from people and airports. In Europe the usual limit for small
   drones is 120 m. Rules differ from country to country, so check yours before you fly.

### Go deeper

- **Equations:** hover: thrust of each rotor = m g ÷ 4 · speed of the air pushed down v = √(T ÷ (2 ρ A)) · power
  P = T v ÷ efficiency · forward pull = m g tan(tilt).
- **Worked example: a 1.4 kg drone, four rotors 24 cm across**
  1. Its weight is 13.7 N, so each rotor carries 3.4 N.
  2. The discs together cover 0.18 m², and the air goes down through them at about 5.6 m/s.
  3. That takes at least 76 W. With real rotors and motors, at 50% overall, about 153 W.
  4. A 70 Wh battery, 85% used, lasts about 23 minutes.
  5. Rotors twice as wide would halve the power. That is why helicopters have such large ones.
- **Calculator ("hover"):** mass 0.25–25 kg, rotor size 8–80 cm, 4, 6 or 8 rotors, battery 10–1,000 Wh. Results: air speed
  through the rotors, power, minutes. It says "too much power for this battery" when the answer is under 3 minutes.
- **Sources:** EASA, open category, 120 m and the classes:
  `https://www.easa.europa.eu/en/domains/drones-air-mobility/operating-drone/open-category-low-risk-civil-drones` (opened
  and read). How speed differences turn the drone: `https://arxiv.org/pdf/1908.07401`, page 3 (opened and read).
- **Turkish rules:** the authority's site did not answer while planning, and news reports from 2026 describe new rules. Give
  no Turkish weight limits or classes unless the text in force can be read; link to the authority instead (**check**).

### Why and how

1. How does a drone turn on the spot? ✔ One pair of rotors speeds up, the other slows. ✗ With a rudder · ✗ By tilting its
   legs · ✗ By stopping one motor. Step 4.
2. Why do two rotors turn the other way? ✔ So their twisting effects cancel out. ✗ To make less noise · ✗ To cool the
   motors · ✗ To look balanced. Step 4.
3. How does it start to move forward? ✔ The back rotors speed up and it tilts. ✗ The front rotors speed up · ✗ A propeller
   at the back pushes · ✗ The blades change their angle. Step 3.
4. Why does it need a computer? ✔ It can't balance by itself. ✗ To charge the battery · ✗ To take photos · ✗ To make the
   motors stronger. Step 5.
5. What happens when all four speed up equally? ✔ It climbs. ✗ It turns · ✗ It moves back · ✗ It lands. Step 2.

Numeric: the thrust of each rotor for a drone of 0.8, 1.2, 1.6 or 2 kg with 4 rotors.

## `autonomy`: Flying without a pilot on board

**Drawing:** a small fixed-wing uncrewed aircraft on a survey route over fields, a pilot at a ground station, radio links as
dashed lines, and a panel showing what the aircraft "sees". Civil work only: no weapons, no military scene.
**Words:** `uas`, `remote-pilot`, `autonomy`, `detect-and-avoid`, `geofence`, `lost-link`.

1. **No pilot on board, but someone in charge.** The aircraft, the ground station and the radio link between them work as one
   system. A remote pilot watches over it, sometimes from very far away.
2. **Three different things.** *Remote control*: a person steers. *Automatic*: it follows a plan made beforehand, like an
   autopilot. *Autonomous*: it can choose for itself what to do when something unexpected happens.
3. **Sense, decide, act.** Satellites tell it where it is, and cameras, radar and other sensors what is around it. The
   computer compares this with the plan and moves the controls, again and again.
4. **Seeing others.** A pilot looks out and gives way. An aircraft without one must do it another way: listen for the signals
   of other aircraft, look with sensors, and move aside in time.
5. **If the link is lost.** The aircraft must know beforehand what to do: wait, come back, or land at a safe place. The same
   goes for a weak battery or a failed motor.
6. **Trust has to be earned.** Good uses are long, dull or dangerous jobs: checking power lines, mapping, watching fires,
   carrying medicine. The more people could be hurt, the more proof the authorities ask for.

### Go deeper

- **Equations:** closing speed = v₁ + v₂ · warning time = distance ÷ closing speed · time for a sideways move t = √(2 s ÷ a) ·
  delay of a satellite link ≥ path ÷ speed of light.
- **Worked example: a drone at 25 m/s meets a light aircraft at 60 m/s, head on**
  1. They close at 85 m/s. Seen from 2 km away, that leaves 23.5 s.
  2. Finding it, deciding and starting to turn takes, say, 5 s. That leaves 18.5 s.
  3. Moving 150 m aside at 2 m/s² takes 12.2 s: enough. Seen from only 1 km away, it would not be.
  4. Through a satellite 35,786 km up, a command goes up and down in at least 0.24 s, and the answer needs as long again.
     So the aircraft must keep itself steady.
- **Calculator ("avoid"):** both speeds, detection distance, delay, sideways acceleration. Result: metres aside when they
  meet, against the 150 m wanted. (150 m, 5 s and 2 m/s² are example values, and the page says so.)
- **Sources:** EASA pages on the open and specific categories (opened). One agency page each for detect-and-avoid and lost
  link still has to be found (**check**). The American rule for flights out of sight was reported cleared but not published
  on 25 December 2026: don't describe it as in force.

### Why and how

1. What is the difference between automatic and autonomous? ✔ An autonomous aircraft can choose what to do when something
   unexpected happens. ✗ None · ✗ Automatic aircraft have no computer · ✗ Autonomous ones are always larger. Step 2.
2. What should it do if the radio link is lost? ✔ Follow a plan made beforehand. ✗ Switch off · ✗ Climb until it is found ·
   ✗ Fly on forever. Step 5.
3. Why is meeting other aircraft hard? ✔ Nobody on board can look out. ✗ Radios are forbidden · ✗ It flies too slowly ·
   ✗ Other aircraft are invisible. Step 4.
4. Who is responsible during the flight? ✔ The remote pilot and the operator. ✗ Nobody · ✗ The satellite · ✗ The passengers.
   Step 1.
5. Which job suits it well? ✔ Checking long power lines. ✗ Serving meals · ✗ Repairing engines · ✗ Selling tickets. Step 6.

Numeric: seconds until two aircraft meet, from 1.5, 2 or 3 km at 60, 80 or 100 m/s.

## `airtaxi`: Air taxis

**Drawing:** one air taxi of our own design with a wing, six tilting rotors and four seats. Steps 1 to 3 show one flight:
straight up, rotors tilting, cruise on the wing, with a power bar beside it. Step 4 shows the battery as a bar cut into
take-off, cruise, landing and reserve. Steps 5 and 6 show a landing place on a roof and the city around it.
**Words:** `evtol`, `vertiport`, `transition` (check that it is free), `disk-loading`, `distributed-propulsion`.

1. **Up like a helicopter.** An air taxi needs no runway. Several electric rotors lift it straight up. This takes the most
   power of the whole flight.
2. **Changing over.** Rotors tilt forward, or others push from behind. The aircraft speeds up, and the wing takes over the
   weight bit by bit.
3. **Along like an aeroplane.** Once the wing carries it, the flight needs far less power than hovering.
4. **Every minute counts.** The battery must cover take-off, flight and landing, and still keep a reserve. That leaves short
   trips, such as from an airport to the city.
5. **Many motors, one safe flight.** With several rotors, one can fail and the others carry on. Slow blade tips make less
   noise, which matters above houses.
6. **More than an aircraft.** It also needs landing places, chargers, a way through busy skies, and rules. Will it be useful
   to many people, or only a costly ride? That is still open.

### Go deeper

- **Equations:** hover power P = T √(T ÷ (2 ρ A)) ÷ FM · cruise power P = m g V ÷ ((L/D) η) · disc loading = m g ÷ A.
- **Worked example: 2,200 kg, six rotors 2.8 m across, a 150 kWh battery**
  1. The rotors cover 37 m². Hovering takes about 513 kW, with 65% of the power becoming lift.
  2. At 60 m/s on the wing, with a glide ratio of 11 and 75% efficiency, it needs about 157 kW: under a third.
  3. Two minutes of hovering use 17 kWh, 50 km of cruise 36 kWh and a 20-minute reserve 52 kWh: 105 kWh together.
  4. The reserve is the largest part. Without it the range would look much better, but nobody could divert.
  5. One large rotor 11 m across, as on a helicopter, would hover on about 320 kW at the same efficiency.
- **Calculator ("taxi"):** mass, total rotor area, speed, glide ratio, battery, minutes of hover, reserve. Result: distance
  that is left; "not enough for take-off and reserve" instead of a negative distance.
- **Sources:** NASA, Johnson and Silva, *NASA concept vehicles* paper (opened; tables on pages 9 and 12 give disc loading and
  power for several designs): `https://ntrs.nasa.gov/api/citations/20210026170/downloads/1521_Johnson%20%26%20Silva_122721%20.pdf`.
  The state of certification: AIN, 1 December 2026 (opened; first paragraphs only, the rest is for members). The glide ratio,
  the efficiencies and the battery are example values, and the page says so. NASA's own designs are at about 5 to 9 counted
  over the whole aircraft with losses; ours is 11 × 0.75 = 8.3, within that range.

### Why and how

1. When does it need the most power? ✔ When hovering and climbing straight up. ✗ In cruise · ✗ While parked · ✗ When gliding.
   Step 1.
2. Why have a wing at all? ✔ It carries the weight for far less power. ✗ To store luggage · ✗ To look like an aeroplane ·
   ✗ To land on water. Step 3.
3. Why are the trips short? ✔ The battery must also keep a reserve. ✗ The seats are hard · ✗ It can't turn · ✗ The rotors
   get tired. Step 4.
4. What is the advantage of many rotors? ✔ If one fails, the others carry on. ✗ They need no power · ✗ They are always silent
   · ✗ They replace the battery. Step 5.
5. How do you make it quieter? ✔ Slower blade tips. ✗ Smaller, faster rotors · ✗ A louder radio · ✗ Flying lower. Step 5.

Numeric: energy for 30, 40, 50 or 60 km at 150 kW and 200 km/h.

## How to build it

1. `tools/drawings/lesson_<id>.py` for each, starting from `lesson_heli.py` (rotors) and `lesson_backup.py` (cards); ids at the
   end of `ORDER` in `lessonkit.py`.
2. `PHYS`: `erange`, `hoverp`, `avoid`, `taxi`, with every number above in `deep.test.mjs`. Edges: no battery left after the
   reserve, a detection distance shorter than the delay, no wing speed.
3. In `Main.dc.html`: `LESSON_N`, `LESSON_PIC`, `LESSON_GROUPS` (new group), `flyLink` (`drone` → the helicopter's hover
   exercise), one template each in `numQs()`, and the new "Where are we now?" box with its labels, used only by these lessons.
4. Replace "20" by "24" wherever lessons are counted by hand (README, search texts). The promo videos say 20 lessons: post
   them before this ships, or make them again.
5. About 230 new strings a session. New Turkish words for the user to check: yakıt hücresi, sıvı hidrojen, enerji
   yoğunluğu, dört pervaneli, eve dönüş, uzaktan pilot, otonom, algıla ve kaçın, hava taksisi, dikey havalimanı. Look in the
   DHMİ dictionary first. "İHA" is the usual Turkish word for an uncrewed aircraft; "drone" is used for small ones.

## Later, only if wanted

- Anatomy pages in 2D and 3D, all our own designs: a drone, an air taxi, a hydrogen airliner, a solar aircraft. The drone
  first: it is small, and its few parts can spread apart nicely.
- A drone in Let's fly!, built on the helicopter's hover controls.

## Done means

- All tests pass, and every **check** mark above is settled: confirmed on a page that opens, or the claim is gone.
- The "Where are we now?" box is checked on the day of building and carries that date.
- Nothing missing in the Turkish, Dutch and German files.
- Each step looked at on a desktop and at 375 px, in English and in Turkish or German, and once with reduced motion.
