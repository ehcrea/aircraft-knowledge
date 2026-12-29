# Plan: "Young explorers", a path for children

Status: written on 2026-12-29. Both sessions are built on the branch `young-explorers` (2026-12-29): six stops, the last page (`#young/end`), the
links from the home page and "How it works", and the search texts. Shipped on 2026-12-29.

A simple route through the site for children of about 7 to 10, alone or with a grown-up. Six stops. Each stop has one question,
one moving picture, a few short sentences, something to try at home and one question to answer. A button reads the page aloud
where the device can do that privately.

## Why

A check of the site on 2026-12-28 and 29 (reading formula on the English texts, a rough guide only; no child has tested it):

- The lessons read at about age 9 to 13, the part descriptions at 11 to 12. Under 10, most of it is too hard.
- An aircraft page shows about 20 numbered parts at once.
- Nothing is read aloud, and nothing invites a child to try something.
- The footer links to Instagram, Facebook and TikTok, which are for ages 13 and up.

## What it is

| Address | Page |
|---|---|
| `#young` | The start: six large picture cards in a row along a dotted flight path, and a small box "For grown-ups" |
| `#young/1` to `#young/6` | One stop each |

Not a seventh tab: the menu already scrolls on phones. The way in is a wide band on the home page, under the opening picture,
and a card at the top of "How it works".

### A stop, from top to bottom

1. **The question**, large.
2. **The picture**, moving, with no words in it. Tapping it does nothing.
3. **Two to five short sentences**, in larger type (20 px on a phone). The button **Read to me** stands beside them.
4. **Try it yourself**: what you need, then two to four steps, each with its own small drawing, then "What did you see?", which opens the
   explanation on a tap, so the child looks first and reads after.
5. **One question** with three answers. A wrong answer says "Not quite. Try again." No points, stars or timer.
6. **Next stop**, and a quiet link "Want to know more?" to the full lesson.

After stop 6: "You made it round!", with a link to fly freely in Let's fly! and one back to the start.

## The six stops

Draft English texts. By the same formula, every text below reads at school grade 4 or lower.

| # | id | The question | The picture | Try it yourself | Full lesson |
|---|---|---|---|---|---|
| 1 | `wing` | How does a heavy aeroplane stay up? | The airliner flies along; air dots bend down behind the wing | Spoon under the tap | `lift` |
| 2 | `push` | What pushes an aeroplane forward? | Air goes in at the front of an engine and shoots out at the back | Balloon on a string | `engines` |
| 3 | `steer` | How does a pilot steer in the sky? | The aircraft from behind; a flap moves, then the aircraft tilts | Paper plane with bent edges | `axes` |
| 4 | `float` | How does a balloon fly without wings? | A burner lights, the balloon rises past a church and trees | Paper spiral over a radiator | `balloon` |
| 5 | `spin` | How can a helicopter stand still in the air? | A helicopter hovers over a meadow, the grass bends outwards | Paper helicopter | `heli` |
| 6 | `water` | Can an aeroplane land on water? | The floatplane skims over a lake and lifts off | Foil boat with coins | `seaplane` |

### Texts

1. **wing.** The wings do the work. As the aeroplane races forward, each wing bends the air down. When you push air down, the air
   pushes you up. That push is called lift.
   - *Try:* Hold a spoon loosely by its handle under a thin stream of water. Touch the water with the round back of the spoon. What
     happens? → The water bends around the spoon, and the spoon is pulled into the water. A wing bends air in the same way.
   - *Question:* Which way does a wing push the air? **Down** / Up / Nowhere
2. **push.** A jet engine takes in air at the front and shoots it out at the back, very fast. The air goes back, so the aeroplane goes
   forward. A propeller does the same with a lot of air.
   - *Try, with a grown-up:* Thread a string through a straw and tie it between two chairs. Blow up a balloon, tape it to the straw
     and let go. → The air rushes out at the back. The balloon shoots forward.
   - *Question:* The air shoots out at the back. Which way does the aeroplane go? **Forward** / Backward / Down
3. **steer.** There are no roads up there. The pilot moves small flaps on the wings and the tail. A flap turns the air a little, and the air
   pushes the aeroplane round.
   - *Try:* Fold a paper plane. Bend both back edges up a little and throw it. Then bend them down. Then bend one up and one down.
     → Up lifts the nose. Down drops the nose. One of each makes it roll and turn.
   - *Question:* What does a pilot move to steer? **Small flaps** / The wheels / The windows
4. **float.** Warm air is lighter than cold air. A burner heats the air inside the balloon. When the balloon with its warm air weighs less
   than the cold air it pushes away, it rises.
   - *Try, with a grown-up:* Cut a paper circle into a spiral. Hang it on a thread high above a warm radiator. Wait and watch.
     → The warm air goes up and turns the spiral.
   - *Question:* What does warm air do? **It goes up** / It goes down / It stands still
5. **spin.** Its long blades are wings that spin. They push air down all the time, even when the helicopter does not move. So it can
   hover like a bee.
   - *Try:* Cut and fold a strip of paper into two blades and a stem. Put a paper clip on the stem. Drop it from high up.
     → The air pushes on the blades and makes them spin. The paper falls slowly.
   - *Question:* What are the blades of a helicopter? **Wings that spin** / Big fans to cool the pilot / Umbrellas
6. **water.** Some can. They stand on two floats, like little boats. A float pushes water away, and the water holds it up. To take off, the
   aeroplane skims over the water until its wings can lift it.
   - *Try:* Make a boat from kitchen foil. Put coins in it, one by one. Then try a wider boat. → A wider boat pushes more water away, so it
     carries more coins.
   - *Question:* What holds a floatplane up on the water? **Its floats** / Its wheels / Its windows

## Choices, and why

1. **Own drawings, not the lesson pictures.** I looked at 13 lesson steps without their labels. They still hold graphs, force
   arrows and cut-aways. The new scenes reuse our own aircraft shapes (`lesson_axes.side()`, the helicopter, the floatplane, the
   balloon) with a sky, a few air dots and one thing that moves.
2. **Only civil aircraft.** No fighter or military drone on this path.
3. **Read aloud must be private.** Browsers offer two kinds of voice: on the device, or remote (`localService` false), where another
   service speaks the text. Use only voices on the device, in the right language, and never fall back to a remote one or to a wrong
   language. Without such a voice the button isn't shown. In the test browser on this Mac on 2026-12-29 every voice offered
   for English, Dutch and German was a remote Google voice, and there was no Turkish voice. That browser runs without a window;
   the everyday browsers and the iPhone still have to be tried. The page must work fully without the button.
   *Session 1:* with a window's graphics switched on, the same Mac offered its own voices in all four languages, Turkish included.
   Not chosen: recorded speech. It would be the same everywhere, but it means sound files in four languages and a voice to record.
4. **Nothing is stored.** No name, age, progress or voice choice is kept, not even in the browser.
5. **No links out for children.** On these pages the footer shows no social links, and nothing opens another site. The rest of the site is
   still one tap away in the menu; the box "For grown-ups" says so.
6. **Honest physics.** The spoon shows that a stream bends round a curved shape and that the shape is pulled. Sources disagree about
   the cause in water (sticking to the curve, pressure, surface tension), so the page says what happens and does not name an effect.
   No "air on top has further to go".

## Safety of the experiments

Each has a small box: what you need, how long it takes, and whether a grown-up should help.

- **Balloon:** "With a grown-up". Balloons can choke children under 8 when they are not blown up or have burst. Say: a
  grown-up blows it up and throws the pieces away.
- **Radiator:** a warm radiator, never a candle or a cooker. "With a grown-up". A grown-up hangs it up.
- **Scissors:** children's scissors.
- **Dropping from high up:** hold it up as high as you can reach. Do not climb on a chair or lean out of a window.
- **Water:** wipe the floor; the coins go back to a grown-up, away from small children.

Try all six for real before shipping. Sources disagree on which way a paper plane goes with its edges bent up: most say up, one
says down, so stop 3 matters most.

## How to build it

1. `tools/drawings/young.py`: the six scenes, the small step drawings and the cards, written between markers in `Main.dc.html` like the
   lessons. Every movement has a still picture for reduced motion.
2. `Main.dc.html`: `YOUNG()` with the texts, the view `young` in `readHash()` and `hashOf()`, the start page, the stop, the band on the home
   page, the card in "How it works", the footer without social links in this view.
3. **Read to me**: starts and stops with the same button, stops when you leave the page or change language, reads the question, the text
   and the steps, not the wrong answers. Voices can arrive late, so the button may appear a moment after the page.
4. Page titles, and the texts as plain HTML for search engines (`seo_content.mjs`, `build.py`).
5. `tools/tests/young.test.mjs`: six stops, one right answer each, links to lessons that exist, all texts in four languages, English texts
   at grade 4 or lower and sentences of at most 22 words, only device voices chosen (with a made-up list of voices), nothing stored.
6. Translations: about 110 texts in three languages, with "sen" in Turkish, "je" in Dutch and "du" in German. Short sentences count
   more than a literal translation.

## Sessions

| Session | What | Result |
|---|---|---|
| 1 | The start page, the page for a stop, Read to me, stops 1 to 3 with their experiments, tests | Works at `#young`, with no link to it from the site yet |
| 2 | Stops 4 to 6, the last page, the band on the home page, the card in "How it works", search texts | Everything linked |

Both sessions go out together, so nobody meets half a path. One pull request at the end, or one each if you prefer.

## For you to do

- Try the experiments at home, if possible with a child, and say where they get stuck.
- Listen to Read to me on your iPhone in Turkish.
- Check the Turkish words: Genç kâşifler or Küçük kâşifler, Kendin dene (already used), Bana oku, kaldırma kuvveti, pervane, şamandıra
  or yüzer (use the word the seaplane lesson has).

## Later, only if wanted

- Sheets to print: built 2026-12-29. `#young/print` has all six, `#young/print/2` the one of stop 2. One page each, on A4 and US Letter, plus a spiral and three paper helicopters to cut out. They use the texts and drawings of the stops, so nothing has to be kept in step.
- Discovery flights in Let's fly!: calm trips with things to find. The last page would link to them.
- More stops: how a pilot finds the way, what happens at the airport, how people learned to fly.

## Done means

- Six stops, in four languages, on a phone and a desktop, with animations on and off, and by keyboard alone.
- Every experiment tried for real and working as the page says.
- With no voice on the device, no button and no gap. No request leaves the site when it reads.
- All test sets pass, and the lessons and the game are unchanged.

## Sources

- Paper helicopter: https://www.jpl.nasa.gov/edu/resources/lesson-plan/make-a-paper-mars-helicopter/
- Spiral over a radiator: https://science-sparks.com/convection-snakes
- Bent edges on a paper plane: https://schools.sciencenorth.ca/sites/default/files/inline-files/Flight-Part-4-Lesson-Plan.pdf (up is up),
  https://www.pbs.org/wgbh/nova/teachers/activities/3015_wright.html (says down)
- Spoon in water, two explanations: https://interactivetextbooks.tudelft.nl/showthephysics/demos/demo57/demo57.html ,
  https://www.eurekalert.org/multimedia/980433
- Balloons and children under 8: https://www.cpsc.gov/s3fs-public/pdfs/blk_pdf_5087.pdf
- Device and remote voices: https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesisVoice/localService

These were read as search results on 2026-12-29, not page by page. Open each one before writing the page it supports. No source was found
yet for the balloon on a string or the foil boat; look for one in session 1 and 2.

Session 1 opened these: TU Delft confirms the spoon. foldnfly.com/lounge/steer-aim.php says both back edges up makes a paper plane climb, both
down makes it dive, and different bends make it roll. PBS says the opposite for its
own template plane: up dives, down pitches up. The page follows foldnfly and ordinary elevators, so this one must be tried for real. Science North could not be opened. 

Session 2: science-sparks.com was opened and confirms the spiral. Read as search results only: the paper helicopter
(https://www.nasa.gov/sites/default/files/atoms/files/out-for-a-spin.pdf), the balloon on a string
(https://www.grc.nasa.gov/WWW/K-12/rocket/BottleRocket/Shari/propulsion_act.htm) and the foil boat
(https://www.noaa.gov/office-education/outreach-communication/hands-on-science-activities/build-a-boat). None of the results spelled out why a
wider boat carries more; that follows from Archimedes' principle.
