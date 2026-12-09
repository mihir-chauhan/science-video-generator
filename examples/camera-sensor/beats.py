"""Beat sheet: for each narration cue, what is on screen and why.
Keyed by cue start time (seconds) so it stays tied to timeline.CUES."""

BEATS = {
    # s01 hook
    0.5: ("The question writes itself on a dark screen in two lines: \"What did Einstein win his Nobel Prize for?\"",
          "Open with a question the audience thinks it can answer. No diagram yet, so the question is the only thing to read."),
    5.0: ("The question moves to the top. Four answer cards: (a) Relativity, (b) E = mc², (c) Black holes, (d) The photoelectric effect. (a) and (b) light up as they are named.",
          "Quiz format from the group's draft. The viewer commits to an answer before we reveal it."),
    8.3: ("(a), (b) and (c) are struck through with a red line and dim.",
          "Viewers who guessed relativity now want the real answer."),
    9.6: ("(d) gets a check mark. The cards and the question fade. Title: The photoelectric effect. Under it: Nobel Prize in Physics, 1921. A lamp shines blue light on a metal plate labeled 'sodium plate' and electrons leave it. Labels: 'light in', 'electrons out'.",
          "Name the effect and show it in its simplest form in the same breath, so the term has a picture attached from the start."),
    15.6: ("Heading: Every photo starts with light freeing electrons. A phone seen from the back. Lines run from its camera to a grid of pixels labeled 'the sensor behind the lens'. Photons land on the pixels and electrons appear.",
           "Relevance: tie a 1905 result to something in the viewer's pocket before any physics."),
    21.3: ("Title: How a camera sensor works. Road map with four numbered steps joined by arrows: 1 The puzzle, 2 Light into electrons, 3 Seeing color, 4 Reading the numbers.",
           "Signposting. The same four labels return as a chapter tag in the corner for the rest of the video."),

    # s02 wave
    25.2: ("Heading: Light is a wave. One white wave draws in from the left. Heading changes to: Color = wavelength. The wave splits into three: red 650 nm, green 550 nm, blue 450 nm. Wavelengths are drawn to scale, with a bracket under one wavelength of each. Red, then blue, is emphasized as it is named.",
           "Start from what the audience already knows from high school (light is a wave, color is wavelength) before breaking it."),
    33.0: ("Heading: Shine light on metal, electrons pop out. The three waves fade. A lamp sends a blue wave onto the sodium plate. Electrons pop out.",
           "Set up the experiment with the fewest parts: light, plate, electrons."),

    # s03 surprises
    36.2: ("The rig stays: lamp, beam, sodium plate. Two controls appear above it: a brightness slider and a color slider (400 to 700 nm, set to 450 nm). Heading on the right: Three surprises. The lamp switches off.",
           "Two knobs, three results. Showing the knobs first tells the viewer what will be changed."),
    39.0: ("List item 1: Instant, even in dim light. The lamp comes on, dim and blue. A stopwatch labeled 'delay' reads 0.00 s. Electrons leave the moment the light arrives, marked by a ring on the plate.",
           "One idea at a time. The stopwatch makes 'no delay' visible without sound."),
    43.5: ("List item 2: More, not faster (brighter light, same speed). Two bars appear: 'electrons per second' and 'speed of each electron'. The brightness slider moves up. The first bar rises, the second does not move.",
           "Two meters, one rises and one stays, so the viewer compares them directly."),
    48.2: ("List item 3: Color matters (bright red still frees none). Bright blue light is still freeing electrons. Then the color slider jumps to 650 nm with brightness at maximum. The electrons stop, 'electrons per second' falls to zero and the speed bar reads 'none'. A red cross and 'no electrons' appear at the plate.",
           "The biggest surprise gets the longest hold and a clear yes/no."),

    # s04 wave fails
    54.1: ("Nothing new yet. The bright red wave still hits the plate under the red cross and 'no electrons'. The list of three surprises is still on the right.",
           "A short hold on the result before turning to what the wave picture says should have happened."),
    56.0: ("The list fades. Heading: What a wave predicts. Brightness slides up, the red wave grows taller and a 'wave energy' bar fills. Row 1: prediction 'bright red light works' is struck out, experiment 'no electrons'. Row 2: prediction 'dim light needs time' is struck out, experiment 'instant'. The lamp switches to dim blue, electrons leave at once and the stopwatch reads 0.00 s again.",
           "Prediction next to result. The viewer sees exactly where the wave picture breaks."),

    # s05 photons
    63.7: ("Lower third: Einstein, A. (1905), Annalen der Physik 17, 132–148. Heading: Light comes in packets. The smooth blue wave in the beam breaks into separate wave packets. A pointer labels one: photon, one packet of light.",
           "First oral citation, on screen while it is spoken. The wave becoming packets shows the same light, now in pieces."),
    72.0: ("Heading: One photon = one token. Each packet gets a coin outline. The pointer now says 'token'. E = hf starts to appear on the right.",
           "Analogy from the group's draft. An arcade token is familiar and already means 'one indivisible payment'."),
    75.2: ("Under E = hf, three tokens, each with a bar for what it is worth: red 1.91 eV, green 2.25 eV, blue 2.76 eV. Bar lengths are to scale.",
           "The spoken line stays simple (blue is worth more); the equation is there for anyone who wants it. Numbers are computed from E = hc/λ."),
    79.3: ("E = hf fades. A dashed line is drawn down across the three bars: escape fee φ = 2.46 eV. Only the blue bar reaches past it.",
           "The work function as a price. One line, one number."),
    84.0: ("The part of the blue bar past the fee line changes to the electron color and blue gets a check mark. Below: K_max = hf − φ = 2.76 − 2.46 = 0.30 eV, 'left over: its kinetic energy'. Red and green get a cross. The lamp turns bright red: a stream of red tokens hits the plate and bounces off, with a red cross and 'turned away'.",
           "Red tokens arrive in a pile to show that many small payments do not add up. The equation is just 'token minus fee', shown after the viewer has watched it happen."),
    88.3: ("Heading: Brighter = more tokens. The lamp is blue again with brightness at maximum. More tokens arrive per second and more electrons leave. The K_max line stays on screen.",
           "Answers surprise 2 and sets up the bucket later (counting photons)."),

    # s06 lattice
    90.3: ("The experiment fades. A gray chip appears with the caption 'a camera sensor is a silicon chip'. The view zooms into it until atoms appear, each labeled Si. Heading: Same trick, inside a silicon crystal.",
           "Familiar to new: same effect, new material."),
    94.9: ("Heading: Four bonds per atom, two electrons each. One atom is highlighted and its four bonds are numbered 1 to 4. Each bond is drawn as a line with two electron dots.",
           "The bond picture is all the chemistry the audience needs. Flat lattice instead of the real 3D one so every bond is visible."),
    98.7: ("Heading: One photon breaks one bond. The view moves in. A green photon comes down and hits a bond. Caption: photon 2.25 eV, bond needs 1.12 eV. The bond loses one electron: a bright dot labeled 'free electron' drifts off and a ring labeled 'hole' stays behind.",
           "Electron and hole get the colors and shapes they keep for the rest of the video. The electron is not green: it does not remember the photon."),
    106.3: ("Heading: Infrared past 1,100 nm passes straight through. An infrared photon, drawn with twice the wavelength of red, travels down through the crystal and out the bottom. Caption: infrared 1,300 nm, 0.95 eV, bond needs 1.12 eV.",
            "Same rule as the metal: one photon must pay the whole fee. Connects the band gap to the work function."),

    # s07 doping
    111.2: ("Heading: Left alone, the pair snaps back together. The free electron drifts back and drops into the hole with a flash. The bond is whole again.",
            "Shows the problem doping has to solve before showing the fix."),
    114.0: ("Heading: So add a few impurity atoms. The crystal splits into two blocks. In the left block one silicon atom turns into a phosphorus atom, drawn as a square with a P, with one extra electron next to it. Note at the bottom: real chips: about 1 impurity per million atoms (exaggerated here).",
            "We say out loud (on screen) where the picture is exaggerated."),
    116.6: ("The extra electron, labeled 'spare electron', wanders away through the block. The phosphorus square now carries a +. Title over the left block: n-type silicon.",
            "Fixed ions are squares, mobile carriers are dots, so the two are never confused. The + on the square shows the crystal is still neutral."),
    119.1: ("In the right block one atom turns into boron, a square with a B. One of its bonds is short an electron: a ring labeled 'hole'. Title: p-type silicon. A neighbor's electron hops in, then another, so the hole moves two bonds away. The boron square now carries a −.",
            "Shows that a hole moves because electrons hop, not because a particle travels."),

    # s08 junction
    122.2: ("The two blocks become one wider crystal labeled 'n side' and 'p side', with a legend: electron, hole, phosphorus (fixed +), boron (fixed −). Caption: Electrons and holes cross and cancel. Four pairs near the boundary meet and vanish with a flash. A dashed box marks the strip left with only + and − squares: depletion zone. Caption: What's left: fixed charges and an electric field. Three arrows point across the zone from the + side to the − side.",
            "Lattice view first, so the field has a visible cause: the bare fixed charges."),
    130.3: ("The arrows are labeled 'electric field'. Below the lattice the same zone is drawn as a slope: 'the field, drawn as a hill'. A green photon makes a pair inside the zone. In the lattice the electron moves to the n side and the hole to the p side. On the hill the electron rolls down and the hole rises. Labels: 'electron rolls to the n side', 'hole rises to the p side'.",
            "A hill is the simplest picture of a field. No band diagram: this audience has not seen one."),

    # s09 bucket
    136.2: ("Lower third: Fossum & Hondongwa (2014), IEEE J. Electron Devices Society 2(3), 33–43. Heading: One pixel, seen from the side. A slab of p-type silicon with a depth scale from 0 to 5 µm and a dashed n region near the top. One pointer label: pinned photodiode. Blue, green and red photons come in from the top and stop at different, random depths. Each freed electron moves into the n region. On the right, a plot titled 'where each photon stopped' gets one tick per photon in a blue, a green and a red column.",
            "Second oral citation on screen as spoken. Depths are sampled from the real exponential fall-off, so blue stops shallow and red deep, but never at one fixed line."),
    146.5: ("Heading: Each pixel is a bucket for electrons. The n region's outline becomes a bucket and the rest of the slab dims. The depth plot is replaced by a large counter labeled 'electrons' that goes up as photons arrive.",
            "The bucket analogy, introduced only after the real structure, so it reads as a summary and not a substitute."),

    # s10 array
    150.3: ("Heading: Millions of buckets in a grid. The bucket shrinks and neighbors appear around it, each with its own count. The view keeps pulling back until the buckets are too small to see and the grid is a gray rectangle. Caption: a phone sensor has about 12 million.",
            "Keeps the bucket on screen so the grid is visibly made of them."),
    155.5: ("Heading: A bucket only counts electrons. Three buckets up close on the right, each with its count under it. Caption: same light, slightly different counts.",
            "Sets up the next line: a count carries no color. The uneven counts are real shot noise, sampled, not drawn."),
    158.0: ("Heading: The electron doesn't know the color. A red, a green and a blue photon drop into the three buckets, one each, and every count goes up by one. Caption: red, green or blue photon in, one more electron out. On the left the grid turns into the sample photo (hills, a barn, balloons) in grayscale, captioned 'what the chip records'. Heading changes to: So the chip sees in grayscale.",
            "The key limitation, shown directly: every electron looks the same whatever freed it."),

    # s11 bayer
    164.3: ("Heading: A mosaic of color filters, one per pixel. Side view of four pixels. A filter appears over each one: red, green, red, green. 'color filter' is labeled first, in bold. Then the other layers are labeled: microlens, silicon, wiring behind, and an IR-cut filter over the whole sensor.",
            "The color filter is labeled first and in bold because it is the new part. Stack order is the modern back-illuminated one."),
    171.1: ("Heading: Each filter lets its own color through. Red, green and blue photons come down on every pixel. A photon that matches the filter goes through and frees an electron in the silicon. The other two colors stop in the filter with a small ring. Two infrared photons stop at the IR-cut filter.",
            "The viewer watches red and blue stop in the filter."),
    175.2: ("Heading: The Bayer pattern: 1 red, 2 green, 1 blue. Top view. A 2×2 tile, R G over G B, is outlined and then repeats across an 8×6 grid. On the right: red 25%, green 50%, blue 25%.",
            "Pattern first as one tile, then repeated, so the viewer sees the rule and not just a busy grid."),
    181.2: ("Heading: Green gets double because eyes see it best. The grid slides left. A curve is drawn, titled 'how bright each color looks to the eye', with 450, 550 and 650 nm marked and the note 'peak near 555 nm'.",
            "Gives the reason for the extra green instead of asserting it."),

    # s12 demosaic
    185.8: ("Heading: The sensor records one number per pixel. The sample photo as the sensor records it, captioned 'raw mosaic'. A small box on it is magnified into a 5×5 patch on the right. Each cell has its filter color and one number.",
            "The raw data is one brightness number per pixel. Showing numbers prevents the idea that pixels 'see' color."),
    190.3: ("Heading: Demosaicing fills in colors from neighbors. The center green pixel is outlined. Arrows come in from its left and right red neighbors: 'red here = (a + b) / 2'. Arrows from the blue neighbors above and below: 'blue here = (a + b) / 2'. Both lines use the actual numbers in the patch. The center cell takes its full color and shows three numbers. Then a wipe crosses the mosaic and turns it into the color photo, captioned 'after demosaicing'.",
            "A worked example on real values, then the result. The color image is computed from the mosaic by the same rule shown."),

    # s13 readout
    200.3: ("Chapter card: 4 Reading the numbers. Under it: charge → voltage → number.",
            "Signpost for the last part."),
    203.1: ("Heading: Each pixel has a small capacitor. One pixel as a circuit: the pixel's bucket with its electrons, a gate, a capacitor drawn as a smaller bucket, a reset switch up to a line labeled 'reset level', an amplifier and the column wire. A row of five steps at the bottom: 1 reset, 2 read, 3 move, 4 read again, 5 subtract. The reset switch closes, leftover charge leaves the capacitor and a 'capacitor voltage' trace on the right jumps up to the reset level. A dot marks 'read 1'.",
            "The bucket is reused so only the new parts need explaining. A live trace links each action to what the camera measures."),
    208.3: ("Heading: Move the electrons over and the voltage drops. The gate lifts, the electrons hop from the bucket to the capacitor and the trace drops. A dot marks 'read 2'.",
            "Charge to voltage, shown as cause and effect."),
    213.7: ("Heading: More electrons, bigger drop. A dashed trace for a fuller pixel is added. Labels: 40 electrons, 70 electrons. The 70 trace drops further.",
            "One comparison is enough to show 'more electrons, bigger drop'."),
    216.1: ("Heading: Subtract the two readings. A bracket spans read 1 to read 2. Below the plot: signal = read 1 − read 2. Two faint traces with slightly different reset levels show the same drop. Text: The reset offset cancels out.",
            "Shows why two readings are taken, without the term 'correlated double sampling'."),

    # s14 adc
    219.8: ("Heading: One converter at the end of every column. A 6×4 array of small buckets filled to different levels. A wire runs down from each column to a box. The row of boxes is labeled 'converter (ADC)'. One row of pixels lights up: 'this row'.",
            "Audience adaptation: 'converter' in speech, ADC as a label for anyone who knows the term."),
    223.3: ("Heading: Count until the ramp reaches the pixel's signal. Under each box is a gauge with a mark at that pixel's level, labeled 'pixel's signal'. One line labeled 'ramp, climbing' rises through all six gauges together while the number in each box (the 'counter') counts up. When the line reaches a pixel's mark, that counter stops and its box is highlighted.",
            "A ramp and a counter is the simplest real ADC. Six counters stopping at different times shows the parallel conversion."),

    # s15 rows
    232.8: ("Heading: A whole row at once, then the next row. Left: 'the chip', a 12×8 grid of pixels. Right: 'the numbers', an empty table. Each row lights up in turn, an arrow crosses and the row's twelve numbers appear in the table. Heading changes to: The picture is a grid of numbers. The table moves to the center and each cell takes the gray level of its number: '12 × 8 pixels'. It sharpens into a detailed gray picture, 'the same, with more pixels', and then the color photo, 'after demosaicing'.",
            "Ends the chain where the thesis ends: the picture is numbers."),

    # s16 conclusion
    243.3: ("Text: A camera sensor is millions of tiny photoelectric detectors. Under it a row of twelve buckets. Photons rain down and electrons pile up in each one.",
            "Restate the thesis. The buckets are the same ones used since the pixel scene."),
    247.5: ("The thesis line moves up as a heading. Three panels appear one by one. First: a photon, a small crystal, a hole and a free electron, 'light into electrons'. Second: a Bayer mosaic, 'filters sort the color'. Third: a grid of numbers, 'electrons into numbers'.",
            "Review of main points using visuals the viewer has already seen."),
    253.7: ("An n layer on top of a p layer with sunlight falling on it. A wire loops from the n side through a glowing lamp back to the p side, with electrons moving along it. Caption: Solar cells use the same junction for power.",
            "One line, one picture: same junction, different use."),
    256.3: ("The quiz returns. The question in dim text, then the card '(d) The photoelectric effect' with a check mark. Under it: Nobel Prize in Physics, 1921, and 'not for relativity'.",
            "Clincher: close the loop with the opening question."),
}

# scenes without narration: scene id -> (on screen, why)
SILENT = {"s17": ("Rolling credits: the title, 'COM 217 group video', team roles, a note that every frame was rendered from code, the two papers cited in the video in full, then every source from both research documents in two columns, and 'Thanks for watching.'",
                "Assignment requirement. Sources are shortened to author, title and year so the roll is legible; the full list with links is in SOURCES.md.")}
