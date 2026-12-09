# Critique of cut A, "How a camera sensor works" (4:35)

Reviewed: all 16 contact sheets, the first/mid/last frames, 43 extra full-resolution stills, SCRIPT.md, BEAT-SHEET.md, `src/timeline.py`, every `g.text` / `heading` / `g.label` string, the assignment and the rubric. No source was edited.

Size rule used below: the typeface has a cap height of about 0.74 of the font size (measured on the 54 px heading: 40 px caps). So a font size under 40 px gives caps under 30 px. Sizes quoted are the `size=` argument in the code.

Rubric context: the Video block is 53 of 110 points. "Professional appearance", "Clear explanation" and "Creative and original content" are 9 each. Both oral citations are present and on screen while spoken (1:03.7 and 2:16.2), length is in range, and the thesis and main-point review are in s16. Nothing below is about missing requirements. It is about legibility, overload and wording.

---

## Top 10 fixes (ranked by impact)

1. **Raise the text floor.** About 60 meaningful strings are drawn at 28 to 38 px (caps 21 to 28 px). From the back of a classroom they are gone. Set a floor of 44 px for anything that carries meaning and 34 px for axis ticks. Worst cases: slider labels and bar labels in s03 to s05 (30), the s08 legend (30), every dim label in s13 (30), the two-line captions in s10 (30), the eV values inside the token bars (32), the s15 number table (27), the chapter tag (28), the doping note (30), "(ADC)" and "climbing" (28).
2. **s13 and s14 contradict each other.** s13 teaches "more electrons, bigger drop" (voltage goes down). s14 then draws the fullest bucket with the highest "pixel's voltage" line and the largest count. Rename the s14 quantity to "pixel's signal" (on screen and in the narration). Also "reference voltage" means the reset supply in s13 and the ADC ramp in s14. Rename the s13 one to "reset level".
3. **s05 ending is overloaded and its text flashes.** `E = hf` is on screen for about 1.3 s (1:18.2 to 1:19.5). `K = hf − φ`, the arithmetic line and a 30 px footnote all arrive at 1:28.9 and the scene ends at 1:30.0, while the narrator is saying something else ("Brightness is just more tokens"). Tokens pile up and overlap (1:13, 1:26.5). The plate label silently changes from "metal plate" to "sodium plate" at 1:19.5. Restage (see last section).
4. **s13 has 11 labels, a 5-chip step strip, a heading and a graph at once.** Labels collide: "40 electrons" sits on the trace (3:35), a ghost trace runs through "sample 1" (3:38.5), and the 28 px footnote (71 characters) is up for 2.3 s. Restage (see last section).
5. **s09 shows two diagrams during a citation line.** The right-hand strip chart ("where each photon stopped") is never narrated, and at 2:27.0 the new heading prints over that caption while "22 electrons" fades in over the chart. Cut the strip chart and morph in place. Restage (see last section).
6. **The payoff pictures get the least screen time.** s10: the big image is TV static from 2:34.5 to 2:42.0, and a recognizable grayscale photo exists only from about 2:42.5 to 2:44.0, although "the chip sees in grayscale" is spoken from 2:38.0. s15: the number grid, the thesis image of the chapter, is legible for about 1 s (3:59.5 to 4:00.5), then four states go by in 3 s and the color photo holds for under 1 s.
7. **Frames that contradict their own label.** Yellow electrons still in flight beside "no electrons" (0:52.5 to 0:54.5) and beside "turned away" (1:26.5 to 1:27.5). A red beam stub on the plate under a lamp that already reads 450 nm (1:00.5 to 1:01.0). The second experiment result "instant" appears at 1:03.0 and is wiped at 1:03.7. The title cross-dissolves over the quiz question with the lamp ghosting through the text (0:10.5).
8. **s06: the key event is a speck.** The lattice is 11 by 5 atoms and fills the frame. The photon, the hole ring (about 24 px across) and the free electron occupy under 5 percent of it. Label plates cover atoms, and "Si" shows through the semi-transparent plates (1:48.5). Zoom to a 5 by 3 patch for 1:38 to 1:51.
9. **Dead time and blank frames.** Nothing changes in s11 from 2:47.0 to 2:51.5 (4.5 s), s12 from 3:07.5 to 3:10.5 (3 s), s10 from 2:35.0 to 2:38.0 (3 s). Fully black frames at 0:00.0 to 0:01.0, 0:04.5, 0:21.5 and 0:25.0.
10. **One consistency pass.** "Blue" (450 nm) renders violet and will project as purple. Yellow is used for things that are not electrons (sample dots, "signal", "pixel's voltage"). Heading baseline is y = 140, 150, 160 or 165 depending on scene. s08 has no heading at all. Only chapter 4 gets a chapter card. 14 headings use the "X: Y" form. Three headings start lowercase. See the text sections.

---

## Visuals by scene

### s01 Hook (0:00 to 0:25)
- 0:00.0 to 0:01.0: black for a full second before the first stroke. Start the write-on at 0:00.3.
- 0:04.5: the big question fades fully out before the small one fades in. One blank frame-pair. Move and scale the same text instead.
- 0:05.0: cards (a) and (b) appear before (c) and (d). Bring all four in together, then highlight.
- 0:10.5: double exposure. "The photoelectric effect" title, the quiz question, the lamp and the plate are all half-visible on top of each other. The beat sheet says card (d) "grows into the title". It does not. Make it do that: slide and scale the card text to the title position.
- 0:11 to 0:15: "Nobel Prize in Physics, 1921" is 40 px dim grey. Make it foreground color. "electrons out" fades in at 0:12.5, a second after electrons are already flying.
- 0:16 to 0:21: photons over the pixel grid are 2 px strokes about 100 px long. On a projector they vanish. Double the stroke and the amplitude. "the sensor behind the lens" is 34 px dim.
- 0:21.5: black frame.
- 0:22 to 0:25: the road map's fourth item lands at 0:24.0 and the scene cuts at 0:25.0. One second to read four labels. Start the road map at 0:21.3 and land item 4 by 0:23.0. The lower 40 percent of the frame is empty. Move the row down to y = 600.

### s02 Light as a wave (0:25 to 0:36)
- 0:25.0: black frame.
- 0:25.5 to 0:28.5: one white sine wave and a heading for 3 s. Acceptable only because it moves. Draw it on from the left instead of fading in.
- 0:29 to 0:32.5: the best frame in the cut. Leave it.
- 0:33.0: the three waves fade out, then the rig fades in. The beat sheet promised the waves "shrink into a beam". Do that. It is the link between "wave" and "lamp".
- The "blue" wave is violet (see Top 10, item 10).

### s03 Three surprises (0:36 to 0:54)
- Slider labels "brightness", "color", "dim", "450 nm" are 30 px. Bar labels "electrons per second" and "speed of each electron" are 30 px dim. All too small, and the two bars are the evidence for surprise 2.
- 0:39.5 to 0:43: the stopwatch sits at x = 1085, between the rig and the list, with "delay" at 30 px. Put it next to the plate where the electrons leave.
- 0:44 to 0:47.5: the eye has to compare a slider top-centre with two bars bottom-right, 700 px apart. Move the bars directly under the sliders so cause and effect are in one column.
- 0:50.5 to 0:51.5: the beam sweeps through green and yellow on its way to red. Nice touch. Keep it.
- 0:52.0 to 0:54.0: "no electrons" and the red X are up while two or three yellow electrons are still drifting (visible in the s03 last frame at x = 643, y = 545). Delay the X by 0.6 s or clear the electrons first.
- The red X is the same red as the red light. Draw failure marks in the neutral foreground color so red always means 650 nm.

### s04 Why the wave picture fails (0:54 to 1:03.5)
- 0:54 to 0:56: narration says "A wave can't do that" while the screen still shows the s03 list. Fine as a hold, but nothing changes for 2 s.
- 0:56.5 to 0:59: the "wave energy" meter is a thin bar at x = 1085 with a 30 px two-line label. It is the whole argument of this scene and it is the smallest thing on screen. Make the beam's wave visibly taller (it barely grows) and enlarge the meter to three times its width.
- 1:00.5 to 1:01.0: the lamp and slider already read dim, 450 nm, but a red beam stub is still on the plate.
- 1:02.5 to 1:03.5: "dim light needs time" is struck at 1:02.5, "instant" appears at 1:03.0 and everything is replaced at 1:03.7. Under 1 s for the second half of the scene's point. Pull the second row 1.5 s earlier (strike at 1:01.0, result at 1:01.5).
- "wave picture" and "experiment" tags are 28 px.

### s05 Photons and the token (1:03.5 to 1:30)
- Whole scene: the brightness and color sliders from s03 stay on screen for 26 s although nobody touches them until 1:25. They pull the eye. Fade them out at 1:04 and bring them back at 1:25.
- 1:04 to 1:12: right column holds one heading and nothing else for 8 s. The lower third's bottom edge is 8 px from the plate.
- 1:07 to 1:08: the wave "breaking into packets" reads as noise: overlapping scribbles of different sizes. Cut the wave at fixed intervals so the packets are evenly spaced.
- 1:12.5 to 1:15: tokens bunch up and overlap at the plate (1:13.0). The "token" leader line points at empty beam.
- 1:15.5 to 1:17.5: bars grow in. Good. The eV values inside the bars are 32 px in dark-on-color.
- 1:18.2 to 1:19.5: `E = hf` writes on and fades out. On screen about 1.3 s. Either hold it until the end of the scene as a small tag under the bars or cut it.
- 1:19.5: plate label switches from "metal plate" to "sodium plate" with no animation.
- 1:19.5 to 1:24: "you can't combine tokens" is spoken but not shown. The fee line lives in the bar chart on the right, 900 px from the plate where the paying happens.
- 1:25.5 to 1:28: red tokens overlap in clumps of three and four. A red token bounces across the "turned away" label and the X (1:26.5). Blue-era electrons are still in flight.
- 1:28.3 to 1:30.0: heading changes to "Brighter = more photons" (narration says tokens), and at 1:28.9 the formula, the arithmetic and a 30 px footnote appear. 1.1 s to read three lines. Worst overload in the cut.

### s06 Inside silicon (1:30 to 1:51)
- 1:30.5: the beat sheet says the plate fades and we zoom into a chip. The cut fades to black and a chip appears. Weak transition. Shrink the s05 plate into the chip outline.
- 1:31 to 1:32.5: chip caption is readable for about 1.5 s.
- 1:33.5: zoom into the lattice is good.
- 1:35.5 to 1:38: the four-bond count happens in the centre of 55 atoms. Fine, but numbers 1 to 4 are 34 px in small discs.
- 1:38.5 to 1:40: nothing happens for 1.5 s, then the photon enters at the top edge.
- 1:40 to 1:46: see Top 10, item 8. The "photon 2.25 eV   bond needs 1.12 eV" label is parked top-right at 34 px, far from the event. "free electron" and "hole" plates cover neighboring atoms.
- 1:46.5 to 1:50.5: the infrared packet is dull brick on near-black, the lowest-contrast object in the video, and it is the subject of the sentence. Brighten it (keep it off the visible hues, for example a pale salmon). Its two label plates cover a row of atoms and "Si" letters show through.
- 1:50.5 to 1:51: the heading still says infrared after the infrared photon and labels are gone.

### s07 Doping (1:51 to 2:02)
- 1:51 to 1:53.5: recombination is clear. Good.
- 1:54.0: the lattice split is quick but readable.
- 1:55 to 2:02: the "+" on P and the "−" on B are about 14 px superscripts. The spare electron parks on top of the "+" (2:01.7). The "−" on B only appears around 2:01.5, half a second before the scene ends. Make the signs 30 px and show them when the electron leaves and when the hole forms.
- "hole" and "spare electron" plates (32 px) cover atoms and bond electrons.
- The note at the bottom is 30 px dim and has a semicolon and a colon in one line.
- 11 s for split, P, spare electron, n-type, B, hole, hopping, p-type. It is tight but it works because left and right are sequential.

### s08 Junction (2:02 to 2:16)
- No heading. Every other scene has one at the top. Here the top slot is a 30 px legend, and the captions sit under the lattice at y = 745 in lowercase bold. Move the two captions to the heading slot and capitalize them.
- 2:02.5: atoms lose their "Si" letters in a fade. Fine.
- 2:03 to 2:10.5: the bottom 35 percent of the frame is empty while the lattice is crammed into the top half.
- 2:08 to 2:10: the field arrows have no label. `s08_junction.py` line 114 draws "electric field" with alpha multiplied by 0. Turn it on. It is the term the narrator says.
- 2:10.5 to 2:16: legend, three region labels, a 68-atom lattice with jiggling carriers, three arrows, a hill, three captions and the doping note are all on screen. Dim the lattice to 30 percent when the hill arrives so the hill is the subject.
- The doping note from s07 stays for the full 14 s and sits 40 px under the hill fill. Fade it at 2:03.
- Color check: electrons yellow, holes pink rings, P teal squares, B orange squares. Consistent here.

### s09 Pixel as a bucket (2:16 to 2:30)
- See Top 10, item 5, and the restaging section.
- "One pixel, seen from the side" is centred on the pixel (x = 860), not on the frame. Every other heading is at x = 960.
- Depth ticks are 30 px. "silicon" is 32 px dim. "where each photon stopped" is 30 px dim.
- The absorption rings in photon color overlap the "n" label (2:21).
- 2:28.5: a red photon passes down through the floor of the bucket. With the bucket drawn, that reads as a leak.
- 2:27 to 2:30: the depth axis and "silicon", "p" are left ghosted behind the bucket. Remove them fully.
- Heading at y = 140 crowds the chapter tag.

### s10 One pixel to millions (2:30 to 2:44)
- 2:30.5 to 2:33.5: zoom out through buckets with counts. Good. Buckets are clipped at the left edge at 2:32 (acceptable in motion).
- 2:34.0: mid-zoom frame: the noise image fills the left two-thirds with a hard right edge at x = 1276 and a soft top edge under the heading. Ugly for about 0.5 s. Ease the image to its final rectangle before the bucket layer has fully gone.
- 2:34.5 to 2:42.0: the image is random grey static with the caption "a phone sensor: about 12 million of these". It reads as a broken video feed. Show the grayscale photo from 2:38.0, when the sentence that needs it begins.
- 2:35.7 to 2:37.9: "same light, slightly different counts: / photons arrive at random", 30 px dim, two lines, 2.2 s, not narrated. Cut it. Shot noise is a second idea.
- 2:38 to 2:41: photons drop into three 170 px buckets in the right third. The idea "any color, same electron" deserves the centre of the frame.
- 2:42.5 to 2:44.0: the grayscale photo finally resolves. 1.5 s.

### s11 Filters and Bayer (2:44 to 3:05.5)
- 2:44.5: fade to near-black between s10 and s11. A zoom from the grayscale photo into four of its pixels would carry the idea.
- 2:45 to 2:47: filters drop on. Good.
- 2:47.0 to 2:51.5: nothing changes for 4.5 s.
- 2:52 to 2:55: photons, three new labels and a 28 px note ("covers the whole sensor") arrive while the narrator explains filtering. The IR-cut filter is labelled but never shown doing anything, and s06 just told the viewer infrared passes through silicon. Either show one infrared packet stopped at that layer or drop the label. Keep "color filter" as the only label during this line. Add the others in the dead 4.5 s above.
- Absorption is shown as a faint ring inside the filter. Too subtle. Let the blocked photon visibly shrink and fade inside the filter.
- 2:55.5 to 2:57.5: the 2 by 2 tile builds at x = 580 to 770, upper left of an empty frame. Build it large and centred, then shrink it into the corner of the grid.
- 2:58 to 3:01: grid and legend sit right of centre (group centre about x = 1160). Left quarter empty.
- 3:01.5 to 3:05.5: eye curve. Good. "peak near 555 nm" is 30 px dim, "nm" is 28 px.
- Bayer "blue" is violet.

### s12 Demosaicing (3:05.5 to 3:20)
- 3:06.0: hard dissolve from s11.
- 3:07.5 to 3:10.5: static for 3 s.
- 3:10.5 to 3:15: the worked example is the right idea. Problems: the three values written into the centre cell are 30 px on a brown fill (dark grey on brown until 3:15, unreadable at 3:14). The blue example is (36 + 36) / 2 = 36, which looks like nothing was computed. Pick a pixel whose two blue neighbors differ.
- Arrowheads overlap the digits "36" above and below the centre cell.
- 3:15.5 to 3:16.5: the wipe to the color photo is good. The number panel stays lit beside it and competes. Dim it to 40 percent during the wipe.
- "raw mosaic" and "after demosaicing" are 34 px dim.

### s13 Reading one pixel (3:20 to 3:39.5)
- See Top 10, items 2 and 4, and the restaging section.
- 3:20.5 to 3:23: chapter card. Clean. It is the only chapter card in the video. Give chapters 1 to 3 the same 2 s card or drop this one.
- Dim 30 px labels: "reference voltage", "amplifier", "column wire", "capacitor voltage", "time". 34 px: "gate", "reset", "pixel's bucket", "capacitor", "sample 1", "sample 2". Step chips 32 px.
- 3:35: "40 electrons" sits on the solid trace. "sample 2" and "70 electrons" stack beneath it within 200 px.
- 3:38.5: upper ghost trace cuts through "sample 1". The yellow bracket at x = 1826 has no label. The footnote starts 16 px right of the "column wire" label.
- Yellow is used for the sample dots, the bracket and the word "signal". None of those is an electron.

### s14 One converter per column (3:39.5 to 3:52.5)
- 3:40.0: cross-fade from s13 with both layouts faintly visible. Acceptable.
- Layout is the clearest of the last chapter. Keep it.
- "pixel's voltage" contradiction: see Top 10, item 2.
- "(ADC)" and "climbing" are 28 px dim. "this row", "converter", "counter", "reference" are 32 to 34 px.
- The dark vertical bars under the converters are unexplained. A thin baseline under them would make them read as a chart.
- 3:50.5 to 3:52.5: all counters stopped, 2 s hold. Fine.
- Bucket fill here is a flat ochre block, duller than the electron yellow used elsewhere. Match the yellow.

### s15 Row after row (3:52.5 to 4:03)
- 3:53.5 to 3:59: rows read out. Clear. The table digits are 27 px monospace (caps about 19 px). The right table is empty for the first 2 s and the bottom third of the frame is empty throughout. Enlarge both grids by 1.25.
- The first row reads 5, 36, 5, 36, 5, 36. It looks fake even though it is the real mosaic of a flat sky. Start on a row with more variety or begin with row 2.
- 3:59.7: number grid is mid-slide at x = 760 to 1625 while its caption is centred at 960. Mid-grey cells carry mid-grey digits ("82", "57", "76") that cannot be read.
- 3:59.5 to 4:03: 12 by 8 numbers, then "more pixels" (a grey checkerboard that looks like moiré), then grayscale, then color, in 3.5 s. Cut "more pixels". Hold the number grid 2 s, cross-fade each cell to its grey level, then go straight to the photo and hold it 1.5 s.
- "demosaiced: the photo" is jargon in caption form.

### s16 Conclusion (4:03 to 4:20)
- 4:04 to 4:07: twelve small empty buckets with photons. Electrons are specks on the bucket floors. Reuse the s01 phone-and-grid shot, which is what the beat sheet promises.
- 4:07.5: heading shrinks and the first line drops away, leaving a lowercase heading.
- 4:08 to 4:11.5: panels build left to right, so the frame is lopsided for 3.5 s. Draw all three panel frames at once at 30 percent and light them in turn.
- 4:13.7 to 4:16.0: solar cell. 2.3 s for a new diagram and a 44-character caption. It works only because the picture is simple.
- 4:16.5 to 4:20: quiz card return. Good clincher. "not for relativity" is 36 px dim.

### s17 Credits (4:20 to 4:35)
- Team block is readable from about 4:21.5 to 4:26. Good.
- Sources: 62 lines in two columns at about 30 px, visible for about 9 s. Nobody can read them, which is normal for a roll, but the two cited sources are repeated inside the list and the list opens with BYJU'S, Varsity Tutors and Wikipedia. Put the journal papers and patents first.
- Verify `arXiv:2609.39627` and `arXiv:2604.18308`. The first has a sequence number higher than arXiv issues in a month.
- "convertor" (patent titles) and "ADC" spellings are fine as quoted titles.
- The roll ends at 4:34.5 on "Thank you for watching." with half a second to spare.

### Transitions, overall
- Strong (shared object carries over): s02 to s05 on the rig, s06 to s08 on the lattice, s09 to s10 on the bucket, s13 to s14.
- Weak (fade through near-black): s01 to s02, s05 to s06, s10 to s11, s11 to s12, s14 to s15, s15 to s16.

### Color coding audit
- Electrons: yellow everywhere. Bound electrons are a darker yellow. Acceptable. Bucket fills in s14 and s15 are ochre. Match them.
- Holes: pink rings in s06, s07, s08, s09, s16. Consistent, but the ring is 24 px. Make it 36 px with a 4 px stroke.
- Donor ions: teal squares (s07, s08). n regions teal (s09, s11, s16). Consistent.
- Acceptor ions: orange squares (s07, s08). p regions orange-brown (s09, s16). Consistent.
- Photons: colored by wavelength. 450 nm is violet, not blue. Infrared is too dark.
- Leaks: yellow on non-electron items in s13 and s14. Red used for both "650 nm" and "wrong".

---

## Text: on-screen

Rules to apply across all scenes: headings in sentence case with a capital first letter. Diagram labels lowercase. At most two colon headings in the whole video. One name per thing.

Each row: file, current, replacement (equal or shorter), reason.

| File | Current | Replacement | Why |
|---|---|---|---|
| `src/scenes/s01_hook.py` | `metal` | `metal plate` | Same object is "metal plate" from s02 on. (Only longer string in this table. The plate is 800 px wide.) |
| `src/scenes/s02_wave.py` | `1800s: light is a wave` | `Light is a wave` | Colon headline. Date is in the narration. |
| `src/scenes/s02_wave.py` | `color = wavelength` | `Color = wavelength` | Lowercase heading. |
| `src/scenes/s02_wave.py` | `shine light on metal: electrons come out` | `Shine light on metal, electrons pop out` | Lowercase, colon, and narration says "pop out". |
| `src/scenes/s03_surprises.py` | `red frees none, however bright` | `bright red still frees none` | Stilted. |
| `src/scenes/s04_wavefail.py` (also line 72 of `s05_photons.py`) | `If light were only a wave…` | `What a wave predicts` | Trailing ellipsis is a teaser headline. |
| `src/scenes/s04_wavefail.py` | `wave picture` (tag, twice) | `prediction` | Matches the new heading. Shorter. |
| `src/scenes/s04_wavefail.py` (also `s05_photons.py` line 73) | `no electrons, ever` | `no electrons` | Dramatic tag. The rig label already says "no electrons". |
| `src/scenes/s05_photons.py` | `escape fee  φ = 2.46 eV` | `sodium fee  φ = 2.46 eV` | Narration says "fixed fee", never "escape". Carries the metal's name so the plate label need not change. |
| `src/scenes/s05_photons.py` | `sodium plate` (label switch at t = 15.8) | `metal plate` (no switch) | Label pops mid-scene. |
| `src/scenes/s05_photons.py` | `Brighter = more photons` | `Brighter = more tokens` | Narration says tokens at this moment. |
| `src/scenes/s05_photons.py` | `left over: the electron's energy of motion` | `left over: its kinetic energy` | Shorter. High-school term. (Or cut with the formula.) |
| `src/scenes/s06_lattice.py` | `camera sensor: a chip of silicon` | `a camera sensor is a silicon chip` | Colon label. Same length. |
| `src/scenes/s06_lattice.py` | `Same effect, inside a silicon crystal` | `Same trick, inside a silicon crystal` | Narration says "same trick". |
| `src/scenes/s06_lattice.py` | `Each atom: 4 bonds, 2 shared electrons in each` | `Four bonds per atom, two electrons each` | Colon headline, telegraphic. |
| `src/scenes/s06_lattice.py` | `Infrared: too little energy, passes straight through` | `Infrared has too little energy and passes through` | Colon headline. |
| `src/scenes/s06_lattice.py` | `silicon's cutoff is near 1,100 nm` | `silicon absorbs up to ~1,100 nm` | "cutoff" is jargon. |
| `src/scenes/s07_doping.py` | `So: add a few impurity atoms` | `So add a few impurity atoms` | "So:" is a tic. |
| `src/scenes/s07_doping.py` (`NOTE`, reused in s08) | `real chips: about 1 impurity atom per million; exaggerated here` | `real chips have about 1 impurity per million atoms` | Colon plus semicolon in a footnote. |
| `src/scenes/s08_junction.py` | `fixed + ion (phosphorus)` | `phosphorus, fixed +` | "fixed + ion" reads as arithmetic. |
| `src/scenes/s08_junction.py` | `fixed − ion (boron)` | `boron, fixed −` | Same. |
| `src/scenes/s08_junction.py` | `electrons and holes cross and cancel` | `Electrons and holes cross and cancel` | Move to heading slot, capitalize. |
| `src/scenes/s08_junction.py` | `left behind: fixed charges, and an electric field between them` | `What's left is fixed charge and an electric field` | Colon, 62 characters. |
| `src/scenes/s08_junction.py` line 114 | `electric field` (alpha × 0) | `electric field` (visible) | The arrows are unlabelled. |
| `src/scenes/s09_bucket.py` and `s10_array.py` line 94 | `Each pixel is a bucket: more light, more electrons` | `Each pixel is a bucket for electrons` | Colon headline that duplicates the narration word for word. |
| `src/scenes/s10_array.py` | `a phone sensor: about 12 million of these` | `a phone sensor has about 12 million` | Colon label. "these" points at nothing once the buckets are gone. |
| `src/scenes/s10_array.py` | `same light, slightly different counts:` / `photons arrive at random` | cut both lines | Not narrated, 2.2 s on screen, second idea. |
| `src/scenes/s10_array.py` | `Every photon frees the same electron` | `The electron doesn't know the color` | Literally says one electron is freed repeatedly. |
| `src/scenes/s10_array.py` | `red, green or blue photon in:` / `one more electron, nothing else` | `red, green or blue photon in,` / `one more electron out` | Colon, and "nothing else" is filler. |
| `src/scenes/s10_array.py` | `So the chip sees brightness, not color` | `So the chip sees in grayscale` | Narration's wording. Drops a "not X" contrast. |
| `src/scenes/s11_bayer.py` | `wiring, behind` | `wiring behind` | Stray comma. |
| `src/scenes/s11_bayer.py` | `Why double green? Our eyes are most sensitive to it` | `Green gets double because eyes see it best` | Question-then-answer headline. |
| `src/scenes/s11_bayer.py` | `The Bayer pattern: 1 red, 2 green, 1 blue` | keep | A name followed by its definition. One of the two colons worth keeping. |
| `src/scenes/s12_demosaic.py` | `What the sensor records: one number per pixel` | `The sensor records one number per pixel` | Colon headline. |
| `src/scenes/s12_demosaic.py` | `Demosaicing: estimate the missing colors from neighbors` | `Demosaicing fills in colors from neighbors` | Colon headline. US spelling already correct. |
| `src/scenes/s13_readout.py` | `reference voltage` | `reset level` | Clashes with the ADC "reference" in s14. |
| `src/scenes/s13_readout.py` | `sample 1` / `sample 2` | `read 1` / `read 2` | Heading says "readings", steps say "measure", labels say "sample". One word. |
| `src/scenes/s13_readout.py` (`STEPS`) | `measure` / `measure again` | `read` / `read again` | Same. |
| `src/scenes/s13_readout.py` (`STEPS`) | `transfer` | `move` | Heading says "Move the electrons". |
| `src/scenes/s13_readout.py` | `signal  =  sample 1  −  sample 2` | `signal  =  read 1  −  read 2` | Same. |
| `src/scenes/s13_readout.py` | `Move the electrons onto it: the voltage drops` | `Move the electrons over and the voltage drops` | Colon headline. Same length. |
| `src/scenes/s13_readout.py` | `the reset level shifts a little on every read; the difference does not` | `The reset level wobbles. The difference doesn't.` | 71 characters at 28 px for 2.3 s. Semicolon. |
| `src/scenes/s14_adc.py` | `Count until the reference reaches the pixel's voltage` | `Count until the reference reaches the pixel's signal` | Contradiction with s13. |
| `src/scenes/s14_adc.py` | `pixel's voltage` | `pixel's signal` | Same. |
| `src/scenes/s15_rows.py` | `more pixels` | cut (with that state) | See s15 visuals. |
| `src/scenes/s15_rows.py` | `demosaiced: the photo` | `after demosaicing` | Colon, participle jargon. Matches the s12 caption. |
| `src/scenes/s16_conclusion.py` | `millions of tiny photoelectric detectors` (when it stands alone after 4:07.5) | `Millions of tiny photoelectric detectors` | Lowercase heading. |
| `src/scenes/s16_conclusion.py` | `Solar cell: the same junction, used for power` | `Solar cells use the same junction for power` | Colon headline. |
| `src/scenes/s17_credits.py` | `How a Camera Sensor Works` | `How a camera sensor works` | s01 uses sentence case for the same title. |
| `src/scenes/s17_credits.py` | `No stock footage, no generated images.` | `No stock footage or online graphics.` | The rubric asks about graphics found online. "No generated images" invites the AI question the group wants to avoid. |
| `src/scenes/s17_credits.py` | `Thank you for watching.` | `Thanks for watching.` | Stock sign-off. Shorter and less formal. Or cut. |

Strings checked and left alone: quiz question and options, "The photoelectric effect", "Nobel Prize in Physics, 1921", "light in", "electrons out", "Every photo starts with light freeing electrons", "the sensor behind the lens", "How a camera sensor works", the four chapter titles, "Three surprises", "Instant", "even in dim light", "More, not faster", "brighter light, same speed", "Color matters", "brightness", "color", "dim", "bright", "delay", "0.00 s", "electrons per second", "speed of each electron", "none", "no electrons", "experiment", "bright red light works", "dim light needs time", "instant", "wave energy", both lower thirds, "Light comes in packets", "photon / one packet / of light", "One photon = one token", "token", "turned away", "One photon breaks one bond", "photon 2.25 eV   bond needs 1.12 eV", "free electron", "hole", "spare electron", "Left alone, the pair snaps back together", "n-type silicon", "p-type silicon", "n side", "p side", "depletion zone", "the field, drawn as a hill", "electron rolls to the n side", "hole rises to the p side", "One pixel, seen from the side", "pinned photodiode", "depth", "silicon", "where each photon stopped" (cut with the chart), "electrons", "Millions of buckets in a grid", "A bucket only counts electrons", "what the chip records", "A mosaic of color filters, one per pixel", "Each filter lets its own color through", "color filter", "IR-cut filter", "covers the whole sensor", "microlens", "red 25%", "green 50%", "blue 25%", "how bright each color looks to the eye", "peak near 555 nm", "raw mosaic", "after demosaicing", "red here = …", "blue here = …", "Reading the numbers", "charge → voltage → number", "Each pixel has a tiny capacitor", "gate", "reset", "pixel's bucket", "capacitor", "amplifier", "column wire", "capacitor voltage", "time", "40 electrons", "70 electrons", "More electrons, bigger drop", "Subtract the two readings", "subtract", "One converter at the end of every column", "this row", "converter (ADC)", "counter", "reference / climbing", "A whole row at once, then the next row", "the chip", "the numbers", "The picture is a grid of numbers", "12 × 8 pixels", "A camera sensor is", the three panel captions, "not for relativity", "COM 217 group video", the role lines, "Every frame was rendered from code written for this video.", "Cited in the video", "Sources".

Terminology audit:
- bucket / well: on screen and in narration it is always "bucket". "well" appears only in code comments and one beat-sheet row. Fine.
- capacitor / node: always "capacitor". Fine.
- converter / ADC: "converter" spoken, "(ADC)" as a sub-label once. Intended and fine.
- token / photon: mixed in the last s05 heading. Fixed above.
- fee: "escape fee" on screen, "fixed fee" spoken. Fixed above.
- reading / sample / measure: three words. Fixed above.
- reference: two meanings. Fixed above.
- depletion zone (screen) / thin zone (speech) / depletion region (beat sheet). Change the beat sheet to "zone".
- US spelling: "color", "gray", "grayscale", "neighbors", "neighboring" are consistent in all on-screen text and narration. Code comments use "colour" and "centre". Not visible to viewers.

---

## Text: narration

File for all rows: `src/timeline.py` (`CUES`), mirrored in `deliverables/SCRIPT.md`, `deliverables/narration.srt` and `deliverables/BEAT-SHEET.md`.

The script is in decent shape. No em dashes, no "not X, but Y" pairs, and only one rhythm triad (4:07.5), which is the required review of the three main points and should stay. Problems are small: four sentences open with "So", "tiny" appears three times, "leaving / leaves / leaving" appears three times in 30 s, one overclaim, one ambiguous "it", and the s13/s14 voltage contradiction.

| Cue start | Current | Replacement | Words | Why |
|---|---|---|---|---|
| 21.3 | So how did that become the camera in your pocket? | So how did that end up inside your phone's camera? | 10 → 10 | "the camera in your pocket" is a stock tech-explainer phrase. |
| 25.2 | In the eighteen hundreds, everyone agreed light was a wave. Color was its wavelength, long for red, short for blue. | In the eighteen hundreds, physicists agreed light was a wave. Color was its wavelength, long for red, short for blue. | 20 → 20 | "everyone" is an overclaim. |
| 122.2 | Where the two kinds meet, electrons and holes cross and cancel, leaving a thin zone with a built-in electric field. | Where the two kinds meet, electrons and holes cross and cancel. That creates a thin zone with a built-in electric field. | 21 → 22 | Third "leaving" in 30 s. Also splits a 21-word sentence. |
| 136.2 | … describe a refined version of this junction, the pinned photodiode. … | … describe an improved version of this junction, the pinned photodiode. … | 27 → 27 | "refined" is brochure language. |
| 164.3 | The fix is a mosaic of tiny color filters, with one filter sitting over each pixel. | The fix is a mosaic of color filters, with one small filter over each pixel. | 15 → 15 | "tiny" (1 of 3) and "sitting" as filler. |
| 190.3 | So the camera estimates the missing colors from neighboring pixels, a step called demosaicing, and the mosaic becomes a full-color picture. | The camera estimates the missing colors from neighboring pixels, a step called demosaicing, and the mosaic becomes a full-color picture. | 22 → 21 | Fourth sentence-opening "So". |
| 203.1 | Each pixel has a tiny capacitor. It's reset, and its voltage is measured. | Each pixel has a small capacitor. It's reset, and its voltage is read. | 13 → 13 | "tiny" (2 of 3). "read" matches the new labels. If changed, the heading becomes "Each pixel has a small capacitor". |
| 208.3 | Then the bucket's electrons are transferred onto it, and the voltage is measured again. | Then the bucket's electrons move onto it, and the voltage is read again. | 14 → 13 | Passive. Matches the "move" and "read again" chips. |
| 216.1 | Subtracting the two cancels most of the pixel's noise. | Subtracting the two readings cancels most of the pixel's noise. | 9 → 10 | "the two" has no noun. |
| 223.3 | … When it reaches the pixel's voltage, the counter stops, and that count is the pixel's number. | … When the reference reaches the pixel's signal, the counter stops, and that count is the pixel's number. | 25 → 26 | "it" could be the counter. "voltage" contradicts s13. |
| 253.7 | Solar panels work the same way. | Solar panels use the same junction. | 6 → 6 | Accurate, and matches the caption. |
| 256.3 | Not bad for a Nobel Prize that wasn't about relativity. | optional: And it started with the paper that won Einstein his Nobel. | 10 → 11 | "Not bad for a …" is a stock closer. Keep it if the group likes the callback. It does sound like a student. |

Total after all replacements: 638 − 1 − 1 + 1 + 1 + 1 (+1 if the optional closer is used) = 639 or 640 words. Inside 620 to 680. No cue changes by more than one word, so the timing holds.

Lines checked and left alone: 0.5, 5.0, 8.3, 9.6, 15.6, 33.0, 36.2, 39.0, 43.5, 48.2, 54.1, 56.0, 63.7, 72.0, 75.2, 79.3, 84.0, 88.3, 90.3, 94.9, 98.7, 106.3, 111.2, 114.0, 116.6, 119.1, 130.3, 146.5, 150.3, 155.5, 158.0, 171.1, 175.2, 181.2, 185.8, 200.3, 213.7, 219.8, 232.8, 243.3, 247.5.

Notes on kept lines:
- 43.5 "more electrons, not faster ones" and the heading "More, not faster" are a real contrast in the data, not a rhetorical one. Keep.
- 247.5 is a triad, but it is the rubric's "restated main points". Keep.
- 56.0 and 88.3 both use "just". Acceptable in speech.
- 146.5 has a spoken colon ("a bucket: more light, more electrons"). It reads fine aloud. The on-screen copy of the same sentence is what needs to change.

---

## Weakest three scenes and restaging

All within the existing flat 2D dark style, existing durations and existing narration cues.

### 1. s05 Photons and the token (1:03.5 to 1:30)

Problems: lingering sliders, scribble packets, overlapping token piles, the fee shown 900 px from where the paying happens, "can't combine" never shown, two formula flashes, a label pop, stray electrons beside "turned away".

Restage:
- 1:03.5 to 1:04.5: fade the two sliders out. Lower third in. Keep lamp, beam, plate.
- 1:05 to 1:11.7: the continuous beam wave is cut into separate packets, one every 0.6 s, evenly spaced along the beam, at least 1.5 packet-widths apart so none overlap. "photon / one packet of light" label with a leader that tracks one packet for 3 s. Heading "Light comes in packets".
- 1:12.0 to 1:15.0: a coin outline snaps round each packet in turn, front to back. Heading "One photon = one token". No pile at the plate: each token is absorbed on contact.
- 1:15.2 to 1:19.1: right column, three rows (red, green, blue token icon plus bar). Bars grow in that order. Values at 44 px to the right of each bar, not inside. If `E = hf` is wanted, put it under the bars at 1:17.5 and leave it until the end of the scene.
- 1:19.3 to 1:23.8: the plate thickens into a cutaway showing one electron inside it, with a short horizontal dashed line just above labelled "fee" (the 2.46 eV value stays on the bar chart, where a matching dashed line crosses the bars). Two red tokens arrive side by side. Their bars pop up next to the electron, side by side, both short of the line, not stacked. Both bounce off. That is "you can't combine tokens".
- 1:24.0 to 1:25.5: one blue token. Its bar clears the line, the electron leaves, a check lands on the blue row, and the yellow stub past the fee line appears.
- 1:25.5 to 1:28.2: wait until no electrons are in flight. Then six red tokens arrive in a single-file queue, 0.35 s apart. Each bounces with a neutral-color X. Label "turned away" placed right of the plate, clear of the bounce path.
- 1:28.3 to 1:30.0: brightness slider fades back in and moves to "bright". Blue token rate doubles, electron rate doubles. Heading "Brighter = more tokens". Cut `K = hf − φ` and its two lines. If the group wants it, attach "0.30 eV left over" to the yellow stub at 1:24.5 instead.
- Plate label stays "metal plate" throughout.

### 2. s09 The pixel as a bucket (2:16 to 2:30)

Problems: two diagrams during a citation, off-centre heading, 30 px axis, unexplained strip chart, messy cross-fade into the bucket, a photon leaving through the bucket floor.

Restage:
- Remove the right-hand strip chart and the numbered depth axis. If depth matters to the group, keep a single bracket "about 5 µm" on the left edge.
- Centre the cross-section at x = 960 and enlarge it 1.3 times. Heading "One pixel, seen from the side" at the standard position and x.
- 2:16.2: lower third in. Pixel outline draws. The n region (teal dashed) and p body (orange tint) fade in with "n" and "p" at 44 px.
- 2:17.5 to 2:20.5: three photons one at a time, 1 s apart: blue stops near the top, green in the middle, red deep. Each makes a pair. The electron (yellow) drifts into the n region. The hole (pink ring, 36 px) drifts to the p body and fades. This shows the depth behaviour without a second chart.
- 2:21.0: "pinned photodiode" label with leader, timed to the words (it currently appears 3 s early).
- 2:21.5 to 2:26: photons arrive faster, in mixed colors. Electrons stack in the n region.
- 2:26.5: the dashed outline of the n region morphs in place into the bucket outline. Same position, no cross-fade between two layouts. Everything outside the bucket fades to zero (not to a ghost). The counter appears on the right in the space the strip chart used to take. Heading changes to "Each pixel is a bucket for electrons".
- 2:27 to 2:30: photons come only from the top and stop inside the bucket. Counter ticks up. No photon crosses the bucket floor.

### 3. s13 Reading one pixel (3:20 to 3:39.5)

Problems: 11 labels plus 5 chips, label collisions, a footnote nobody can read, three names for a measurement, yellow on non-electrons.

Restage:
- 3:20.3 to 3:23.0: chapter card as is.
- Circuit, left half: label only "bucket", "gate" and "capacitor", at 44 px. Keep the amplifier triangle and column wire as unlabelled 40 percent strokes (s14 introduces the wire). Remove the "reference voltage" rail. Show reset as a small switch on top of the capacitor that closes with a flash.
- Graph, right half: enlarge to x = 1000 to 1820, y = 260 to 780. One axis label, "capacitor voltage", at 40 px. No "time" label. Markers in the foreground color, not yellow.
- Drop the step strip. Let the heading carry the step:
  - 3:23.1 to 3:28.0: "Reset the capacitor and read it". Switch closes, trace rises and settles, marker "read 1" placed above the trace with 20 px clearance.
  - 3:28.3 to 3:33.5: "Move the electrons over and read again". Gate lifts, yellow electrons cross, trace drops, marker "read 2" placed below the trace.
  - 3:33.7 to 3:35.9: "More electrons, bigger drop". Replay the drop as a second, dashed trace for a fuller bucket. Put "40 electrons" and "70 electrons" in the right margin outside the axes, each with a short leader to its level. Nothing sits on a trace.
  - 3:36.1 to 3:39.5: "Subtract the two readings". Remove the dashed trace. A bracket spans read 1 to read 2 with "signal" written on it. Two ghost traces appear, shifted up and down, and the same bracket slides onto each to show equal length. Under the graph, at 40 px, from 3:36.5 to the end: "The reset level wobbles. The difference doesn't."
- Yellow is used only for the electrons in the bucket and the capacitor.
