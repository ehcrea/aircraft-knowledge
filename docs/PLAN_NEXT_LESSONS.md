# Plan: four new lessons

Written on 2026-12-18. Nothing is built yet. The site has 8 lessons; this adds 4, for 12 in all.

| id | Title | Steps | Links to |
|---|---|---|---|
| `instruments` | Reading the instruments | 6 | Cockpit view in Let's fly!, exercise `mist`; the pitot tube |
| `gear` | Landing gear and brakes | 6 | Exercise `landing`; `flaps` step 4 (spoilers) |
| `heli` | How a helicopter flies | 6 | The helicopter and tiltrotor pages |
| `weather` | Ice, rain and lightning | 6 | The turboprop's de-icing boots; the weather radar |

Every lesson gets what the present eight have: an animated drawing with captioned steps, words to know, a Go deeper
panel (equations, worked example, calculator, sources), five "Why and how" questions and all four languages.

## Batches

| Batch | Contents | Why together |
|---|---|---|
| 1 | `instruments` and `gear`, the 345 MPa correction | Both link to Let's fly! and need the same small additions to the shared code |
| 2 | `heli` and `weather` | Both stand alone; each reuses what batch 1 added |

One session and one pull request each. Commit and ship only when the user asks.

**Order in the menu** (`ORDER` in `lessonkit.py`): lift, forces, axes, flaps, **instruments**, phases, **gear**, nav, engines,
press, **weather**, **heli**. Links use the id, so existing addresses keep working.

## Rules

- Plain words first, the formula only in Go deeper. A caption is two or three short sentences.
- Original schematic drawings; no real maker, airline or type in a drawing.
- With reduced motion, each step shows its end state.
- Numbers marked **check** below come from general knowledge. Confirm them against the source or leave them out.
- All worked example numbers were calculated while planning; `deep.test.mjs` must calculate them again.

---

# Batch 1

## `instruments`: Reading the instruments

**Drawing:** the classic panel of six round dials on the right two thirds, in their usual places; on the left a small
trainer that climbs, banks and turns as the dials move. Step 1 adds the pitot tube, the static port and their pipes.
**Words:** `pitot`, `glass-cockpit`, `bank`, `heading-track`.

1. **Six dials.** Most light aircraft have six basic instruments. Three feel the air through small openings outside;
   three use spinning wheels called gyros. Together they tell the pilot what the aircraft is doing, even in cloud.
2. **Airspeed.** The pitot tube faces the wind, and the static port in the side feels only the still air around it. The
   faster the aircraft flies, the bigger the difference in pressure. The dial shows it as speed, with coloured arcs for
   the safe ranges.
3. **Height.** Air gets thinner as you climb, so the altimeter is a pressure gauge marked in feet. The pressure at sea
   level changes with the weather, so pilots set the day's value in a small window.
4. **Climbing or sinking.** The vertical speed indicator shows how fast the pressure is changing. A gentle climb in a
   light aircraft is about 500 feet a minute. It lags by a few seconds, so pilots don't chase the needle.
5. **The gyros.** A spinning wheel keeps pointing the same way while the aircraft moves around it. That drives the
   artificial horizon (nose up or down, wings level or not), the heading indicator and the turn coordinator.
6. **Screens, and a spare.** Airliners show all this on one screen, with the horizon in the middle, speed on the left and
   height on the right. Separate standby instruments stay ready in case the screens fail.

**New glossary words:** `altimeter`, `artificial-horizon`, `gyro`.

### Go deeper

- **Equations**
  - The pitot tube measures dynamic pressure: q = p_t − p_s = ½ ρ V².
  - The dial is marked for sea-level air: V_IAS = √(2 q ÷ ρ_0). So the true speed is V_TAS ≈ V_IAS √(ρ_0 ÷ ρ).
  - Near sea level, 1 hPa is about 27 ft of height.
  - Bank for a standard turn of 3° a second: tan φ = V ω ÷ g.
- **Words only:** why the stall always comes at nearly the same *indicated* speed; what a blocked pitot tube or static
  port does to each dial.
- **Worked example**
  1. A trainer at 3,048 m (10,000 ft) shows 100 kt. The density is 0.905 kg/m³, so it really flies at about 116 kt.
  2. A low comes through and the pressure at sea level is 993 hPa, but the altimeter is still set to 1013 hPa. It shows
     3,000 ft. The real height is about 2,450 ft: 550 ft lower, on the dangerous side.
  3. A standard turn at 100 kt needs a bank of about 15°, and a full circle takes two minutes.
- **Calculator ("dials"):** indicated speed (40–250 kt), height (0–6,000 m), real sea-level pressure (960–1050 hPa).
  Results: dynamic pressure, true airspeed, altimeter error if it is left at 1013 hPa, bank for a standard turn. Line
  under the results: whether the aircraft is lower or higher than the altimeter says.
  - Keep the limits. Faster and higher, air compresses and the simple formula is wrong: for 250 kt at 35,000 ft it
    gives about 449 kt instead of about 427. Say this in a note.
- **Sources:** FAA, *Pilot's Handbook of Aeronautical Knowledge* (FAA-H-8083-25C), chapter 8, Flight Instruments:
  `https://www.faa.gov/sites/faa.gov/files/10_phak_ch8.pdf` (13 MB, say so); the *Instrument Flying Handbook* already
  listed under `nav`.

### Why and how

1. What does an altimeter really measure? ✔ Air pressure. ✗ The distance to the ground by radar · ✗ The time since
   take-off · ✗ The temperature outside. Step 3.
2. The pressure drops and the pilot does not reset the altimeter. What happens? ✔ The aircraft is lower than the dial
   says. ✗ It is higher than the dial says · ✗ The dial stops · ✗ Only the airspeed is wrong. Step 3.
3. Why does the airspeed indicator need two openings? ✔ It compares the rushing air with the still air. ✗ One is a
   spare · ✗ One is for each pilot · ✗ One measures height. Step 2.
4. In cloud, which dial shows whether the wings are level? ✔ The artificial horizon. ✗ The altimeter · ✗ The compass ·
   ✗ The airspeed indicator. Why: in cloud, your own sense of balance can fool you. Step 5.
5. Why does an airliner with screens still have standby instruments? ✔ They work on their own if the screens fail.
   ✗ For decoration · ✗ For the passengers · ✗ Screens cannot show height. Step 6.

Numeric: true airspeed from indicated airspeed at 1,500, 3,000 or 4,500 m.

## `gear`: Landing gear and brakes

**Drawing:** steps 1 and 2 show one main leg large, from the front, with the shock absorber cut open and the leg folding
into its bay. Steps 3 to 5 show the whole narrow-body on a runway with arrows for each slowing force and a distance
scale. Step 6 is a wheel cut open to show the brake discs.
**Words:** `landing-gear`, `bogie`, `tricycle-gear`, `high-lift`.

1. **Legs that give.** Each leg is a tube sliding in a tube, with gas and oil inside. On touchdown the gas is squeezed
   like a spring, and the oil, forced through a small hole, stops the aircraft bouncing.
2. **Folding away.** Wheels in the wind make a lot of drag, so hydraulics fold them into bays after take-off. Three
   green lights tell the pilots that every leg is down and locked. If the hydraulics fail, the legs can still drop by
   their own weight.
3. **Touchdown.** The tyres go from standing still to landing speed in a moment, which is the puff of smoke you see. The
   spoilers rise at once, so the weight moves from the wings to the wheels and the brakes can grip.
4. **Three ways to slow down.** The wheel brakes do most of the work. The spoilers add drag, and reverse thrust turns
   part of the engines' air forward, which helps most at high speed. Anti-skid lets go of a wheel just before it locks.
5. **A wet runway.** At speed, water can lift the tyre off the surface, like a water-ski. The brakes then do almost
   nothing. Grooves in the tyres and in many runways let the water out.
6. **Hot brakes.** All the energy of movement turns to heat in the brake discs. After a hard stop they can glow, so crews
   let them cool. Plugs in the wheels melt first and let the tyre down gently before it can burst.

**New glossary words:** `shock-absorber`, `anti-skid`, `reverse-thrust`, `aquaplaning`.

### Go deeper

- **Equations:** E = ½ m V² · stopping distance d = V² ÷ (2 a) · the most the brakes can do F = μ (W − L) ·
  aquaplaning speed V_p ≈ 9 √p, with V_p in knots and tyre pressure p in psi.
- **Words only:** the landing distance in the certification test is flown without reverse thrust, so it is a margin;
  autobrake holds a chosen deceleration, so adding reverse thrust spares the brakes rather than shortening the stop.
- **Worked example: a 66 t narrow-body touches down at 135 kt (69.4 m/s)**
  1. Energy: about 159 MJ, as much as 275 cars of 1.5 t at 100 km/h.
  2. Slowing at a steady 2 m/s² takes 35 s and about 1,206 m, and needs an average force of 132 kN.
  3. With μ = 0.4 and 92% of the weight on the braked wheels, the brakes can give about 238 kN with no lift left, but
     only about 48 kN while the wings still carry 80% of the weight. That is what the spoilers are for.
  4. At a tyre pressure of 200 psi, aquaplaning is possible above about 127 kt.
  - Say that the mass, μ and the steady deceleration are round, typical values (**check** μ).
- **Calculator ("stop"):** landing mass (40–400 t), touchdown speed (100–170 kt), deceleration (1–4 m/s²), tyre pressure
  (100–240 psi). Results: energy (MJ and cars), distance, time, aquaplaning speed. Line under the results: whether the
  touchdown is above the aquaplaning speed, "on a wet runway the first part of the roll has little grip".
- **Sources**
  - Horne and Dreher, *Phenomena of Pneumatic Tire Hydroplaning*, NASA TN D-2056: `https://ntrs.nasa.gov/citations/19640000612`.
    The 9 √p rule is for a rolling tyre on standing water and is an estimate; say so.
  - SKYbrary, *Brakes*: `https://skybrary.aero/articles/brakes` (spoilers, no reverse thrust in the test, carbon brakes)
  - FAA, *Aviation Maintenance Technician Handbook: Airframe*, the landing gear chapter (already linked under `press`)

### Why and how

1. Why do the spoilers rise right after touchdown? ✔ To put the weight on the wheels so the brakes can grip. ✗ To cool
   the brakes · ✗ To lift the nose · ✗ To make more lift. Step 3.
2. Twice the landing speed: how much more energy must be taken out? ✔ Four times. ✗ Twice · ✗ The same · ✗ Eight
   times. Step 6.
3. What does anti-skid do? ✔ Eases a brake just before its wheel locks. ✗ Spreads sand on the runway · ✗ Steers the
   nose wheel · ✗ Heats the tyres. Step 4.
4. How can the wheels come down if the hydraulics fail? ✔ The locks are released and the legs drop by their own weight.
   ✗ They cannot · ✗ The passengers push them · ✗ The engines blow them down. Step 2.
5. When does reverse thrust help most? ✔ Just after touchdown, at high speed. ✗ When nearly stopped · ✗ In the cruise ·
   ✗ While parked. Step 4.

Numeric: stopping distance at 2 m/s² from 120, 135 or 150 kt.

## The 345 MPa correction (`press`, Go deeper)

The panel says skin alloy 2024-T3 "starts to bend for good at about 345 MPa". One university page gives 345 MPa, but
sources for sheet, which is what a skin is, give less: about 270 to 320 MPa, and about 276 MPa for the clad sheet
normally used.

- Change the sentence to "somewhere around 270 to 345 MPa, depending on the sheet".
- Let the calculator compare with **275 MPa**, the careful end. The example's 69 MPa then becomes about 25% instead of
  20%, so the message stays the same: the margin is large and fatigue is the hard part.
- Update the test and the three translations, and cite a source that can be opened. If a better one turns up (ASTM B209
  or MMPDS minimum values), use its figure.

---

# Batch 2

## `heli`: How a helicopter flies

**Drawing:** the site's light twin helicopter from the side, from above in steps 2 and 4, and a large rotor hub in step 3.
**Words:** `swashplate`, `torque`, `hover`, `autorotation`.

1. **Wings that spin.** Each rotor blade is a thin wing. An aeroplane must move forward to make lift; a helicopter moves
   its wings instead, so it can rise straight up and stay over one spot.
2. **Why there is a tail rotor.** The engine turns the rotor one way, so the body wants to turn the other way. The small
   tail rotor pushes sideways to stop it. The pedals change that push, and so turn the nose.
3. **Three controls.** The collective lever changes the angle of all blades together: up or down. The cyclic stick changes
   each blade's angle as it goes round, which tilts the rotor and moves the helicopter that way. The pedals turn it.
4. **Flying forward.** The blade moving forward meets faster air than the one moving back, so one side would lift more.
   Hinges or bending blades let them rise and fall to even it out. This also limits how fast a helicopter can go.
5. **Hovering is hard work.** Standing still takes a lot of power, because the rotor must throw down still air all the
   time. Near the ground, or with some forward speed, it needs less.
6. **If the engine stops.** The pilot lowers the collective at once. Air now flows up through the rotor and keeps it
   spinning, like a falling maple seed. Near the ground the pilot raises the lever and uses that spin to land softly.

Check which way the rotor turns on the helicopter page, and keep the tail rotor's push consistent with it.

**New glossary words:** `collective`, `cyclic`, `ground-effect`.

### Go deeper

- **Equations:** T = W in the hover · the air speed through the rotor v = √(T ÷ (2 ρ A)) · the least power P = T v; a real
  rotor needs about P ÷ 0.7 · torque Q = P ÷ Ω · tail rotor force F = Q ÷ l.
- **Worked example: 3.5 t with an 11 m rotor at sea level**
  1. Rotor area 95 m², thrust 34.3 kN, so about 361 N on each square metre.
  2. The air goes down through the rotor at about 12 m/s and reaches about 24 m/s below it.
  3. The least power is about 417 kW; with a real rotor, about 600 kW.
  4. At 390 turns a minute (typical for this size, **check**), the torque is about 14.6 kN·m. With the tail rotor 6.6 m
     behind, it must push with about 2.2 kN.
  5. The blade tips move at about 225 m/s. At 240 km/h the tip going forward meets 291 m/s and the one going back 158
     m/s, so at the same angle and area the lift there would differ by about 3.4 times.
- **Calculator ("hover"):** mass (0.5–20 t), rotor diameter (6–30 m), height (0–5,000 m). Results: load on the rotor disc,
  speed of the air, power needed. Line under the results: compare with the same mass at sea level, "a bigger rotor needs
  less power, which is why helicopters have long blades".
- **Words only:** autorotation typically means coming down at about 1,500–2,000 ft/min (**check**).
- **Sources:** FAA, *Helicopter Flying Handbook* (FAA-H-8083-21B), chapter 2 for the aerodynamics and chapter 11 for
  autorotation: `https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/helicopter_flying_handbook/`;
  Leishman, *Principles of Helicopter Aerodynamics* (book), for the 0.7 (**check** edition and chapter).

### Why and how

1. What would happen without a tail rotor? ✔ The body would spin the opposite way to the main rotor. ✗ It could not
   climb · ✗ The rotor would stop · ✗ Nothing. Step 2.
2. How does a helicopter start to move forward? ✔ The rotor tilts forward, and part of its lift pulls it along. ✗ The
   tail rotor pushes it · ✗ The engines blow backwards · ✗ The wheels drive it. Step 3.
3. The engine stops in flight. What keeps the rotor turning? ✔ Air flowing up through it as the helicopter comes down.
   ✗ A battery · ✗ Nothing, it stops · ✗ The tail rotor. Step 6.
4. What needs more power? ✔ Hovering high above the ground. ✗ Flying at a moderate speed · ✗ Hovering just above the
   ground · ✗ They are all the same. Step 5.
5. Why can't a helicopter fly as fast as a jet? ✔ The blades going back meet too little air, and those going forward too
   much. ✗ It is too heavy · ✗ The doors would open · ✗ The tail is too long. Step 4.

Numeric: the rotor area doubles; by how much does the least power change? (× 0.71)

## `weather`: Ice, rain and lightning

**Drawing:** a wing's leading edge, large and cut open, for steps 1 to 3; a turboprop at the gate with a de-icing truck for
step 4; the airliner in cloud for steps 5 and 6.
**Words:** `icing`, `weather-radar`, `walk-around`, `stall`.

1. **Water colder than ice.** Cloud drops can stay liquid well below 0 °C. When a wing hits them, they freeze on its
   front edge in moments.
2. **What ice does.** Ice changes the shape of the wing. Even a rough layer like sandpaper spoils the smooth flow, so the
   wing makes less lift, more drag, and stalls at a higher speed.
3. **Keeping it off.** Jets blow hot air from the engines through the front edges of the wings. Many turboprops have
   rubber boots that swell and crack the ice off. Propellers, windscreens and pitot tubes are heated by electricity.
4. **Clean before take-off.** Snow and frost are washed off with warm fluid, and a thicker fluid keeps new snow from
   sticking for a limited time. If it takes too long to reach the runway, the aircraft goes back for more.
5. **Rain and hail.** Jet engines are tested with large amounts of water and hail. Storms are still best avoided: the
   radar in the nose shows heavy rain, and crews fly around it.
6. **Lightning.** An airliner is struck about once a year on average. The current runs along the outside of the metal
   skin and leaves again, so the people inside are safe. Aircraft made of carbon fibre have a fine metal mesh in the skin
   to do the same. Engineers check the aircraft after landing.

**New glossary words:** `supercooled`, `de-icing-boots`, `bleed-air`.

### Go deeper

- **Equations:** warming at the front edge ΔT ≈ V² ÷ (2 c_p), with c_p = 1,005 J/(kg·K) · water caught on each square
  metre facing the wind ṁ = LWC × V × E · stall speed with ice V_ice = V_S ÷ √(1 − loss).
- **Worked example**
  1. In the cruise at 236 m/s the air warms by about 28 °C where it stops on the wing. At −56.5 °C outside, that is
     still about −29 °C: cold, but there is hardly any liquid water up there.
  2. On approach at 75 m/s it warms by only about 3 °C, so in cloud at −5 °C ice still forms. Icing is mostly a problem
     lower down and slower.
  3. A cloud with 0.3 g of water per m³, at 100 m/s, with half the drops caught: about 0.9 kg a minute on each square
     metre facing the wind.
  4. If ice takes away 30% of the most lift the wing can make, a stall speed of 110 kt becomes about 131 kt.
- **Calculator ("ice"):** outside temperature (−40 to +10 °C), speed (50–250 m/s), lift lost to ice (0–40%), clean stall
  speed (50–140 kt). Results: temperature at the front edge, stall speed with ice, how much higher it is. Line under the
  results: "below freezing at the front edge: ice can form in cloud" or "above freezing there". Add that this is a
  simple estimate, not a way to plan a flight.
- **Words only:** lightning test currents of up to 200,000 A (**check** against SKYbrary or the standard).
- **Sources**
  - FAA AC 20-117: ice as rough as medium or coarse sandpaper can cut lift by up to 30% and add 40% drag:
    `https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_20-117.pdf`
  - FAA AC 91-74B, *Pilot Guide: Flight in Icing Conditions*:
    `https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_91-74B.pdf`
  - SKYbrary, *Lightning Protection Certification of Aircraft*:
    `https://skybrary.aero/articles/lightning-protection-certification-aircraft`
  - "About once a year" comes from one airline's figures (KLM Cityhopper: about 50 strikes a year on 49 aircraft). Look
    for a second source before stating it as a general average.

### Why and how

1. How can rain freeze on a wing in an instant? ✔ The drops are already colder than 0 °C but still liquid. ✗ The wing is
   cooled on purpose · ✗ The engines freeze them · ✗ They are small hailstones. Step 1.
2. Why is a thin, rough layer of ice dangerous? ✔ It spoils the airflow, so the wing loses lift. ✗ Only because it is
   heavy · ✗ It makes the aircraft too fast · ✗ It isn't. Step 2.
3. How do rubber boots remove ice? ✔ They swell with air and crack it off. ✗ They melt it with hot oil · ✗ They scrape
   it · ✗ They paint over it. Step 3.
4. Lightning strikes an airliner. Where does the current go? ✔ Along the outside skin and off again. ✗ Through the
   cabin · ✗ Into the fuel · ✗ Into the batteries. Step 6.
5. Why might an aircraft be de-iced twice before one flight? ✔ The fluid protects for a limited time only. ✗ To earn
   more money · ✗ To wash the windows · ✗ To add weight. Step 4.

Numeric: new stall speed when ice takes 20, 30 or 40% of the lift.

---

# How to build it

1. `tools/drawings/lesson_<id>.py` for each lesson, using `lessonkit.install(..., deep=DEEP, quiz=QUIZ)`. Start from
   `lesson_press.py`. Add the ids to `ORDER`. Lessons with 6 steps need `k_css()` for step 6.
2. New functions in the `PHYS` block, then their checks in `deep.test.mjs`: `isaH` (height from pressure), `tas`,
   `bankFor`, `stop`, `aqua`, `hover`, `ram`, `iceStall`. Test the edges too: no wind-up at zero speed, no ice loss means no
   change, the standard pressure gives no altimeter error.
3. New units in `deepUnits()`: hPa, psi, MJ, °C, kN·m and m/s².
4. One numeric question template per lesson.
5. `flyLink`: `instruments` → `mist`, `gear` → `landing`. Add a way back too: the `mist` exercise could end with a link to
   `instruments`, and `landing` to `gear`.
6. Places that may assume eight lessons: the lesson row and the quiz chips on a phone, the README, the About page and the
   search text. Let counts come from the data.
7. Check sizes: each lesson adds drawing, text and four languages to `app.js`. Note the size before and after.

## Translations

About 100–120 new strings per lesson, so 200–240 per batch. Use "siz" in Turkish, "je" in Dutch and "du" in German.
Terms found in the DHMİ dictionary:

| English | Turkish |
|---|---|
| Altimeter | Altimetre |
| Vertical speed | Dikey hız |
| Gyro | Cayro (the dictionary has "Cayro pusula") |
| Icing | Buzlanma |
| De-icing | Buz çözme |
| Anti-icing | Buzlanmayı önleme |
| Braking | Frenleme |

It has no entry for pitot tube, artificial horizon, autorotation, reverse thrust, aquaplaning or lightning. Reuse the
words the site already has (pitot tube, autorotation, torque, hover, swashplate) and list the new ones for the user
to check.

## Done means

- All `deep`, `fly` and `model3d` tests pass, and the lesson count, five questions per lesson and source links are tested.
- Every **check** mark above is settled: confirmed with a source, or the claim is gone.
- Nothing missing or unused in the Turkish, Dutch and German files.
- Each step looked at on a desktop and on a 375 px phone, in English and in German or Turkish, with reduced motion once.
- The present eight lessons, their links and their quiz questions still work.
