# Design notes

How a Camera Sensor Works, COM 217 group video. One script and one timeline, three finishes: A = `flat`, B = `motion`, C = `hybrid`.
Each entry says what the choice was, why, and which science-communication principle it serves.

## Choices that apply to all three versions

| Choice | Why | Principle |
|---|---|---|
| Open on the quiz "What did Einstein win his Nobel Prize for?" with four answer cards. The right card becomes the title. | Most people guess relativity. Being wrong for a second makes them want the answer. | Hook with a question the audience thinks it knows; curiosity gap. |
| Go from the metal plate straight to a phone in the first 20 seconds. | The audience has to know why a 1905 result matters to them before any physics. | Relevance first. |
| Road map with four chapters, and the same four labels as a tag in the top-left corner for the rest of the video. | Viewers who drift can find their place again. Marc doesn't have to say "now we move on to". | Signposting. |
| Start with light as a wave and color as wavelength. | That is what the audience remembers from high school. | Build from prior knowledge. |
| Same lamp, plate and two sliders (brightness, color) through chapters 1 and 2. | Only one thing changes per beat, so the viewer knows what caused the result. | Change one variable at a time; reduce extraneous load. |
| Three surprises as a numbered list that stays on screen, with a stopwatch and two meters. | Each surprise is visible without sound: the stopwatch reads 0.00 s, one meter rises while the other stays. | Show, don't tell; readable muted. |
| "What a wave predicts" next to what the experiment shows, with the prediction struck out. | The viewer sees where the old idea breaks before the new idea arrives. | Address the misconception directly. |
| Photon as an arcade token, the work function as an "escape fee". | From the group's draft. A token is one payment that can't be split or pooled, which is the whole point of the photon picture. | Analogy to a familiar thing; one analogy carried through. |
| Token bars drawn to scale: 1.91, 2.25, 2.76 eV against a fee line at 2.46 eV (sodium). | The comparison is the argument, so the bar lengths have to be honest. | Accurate quantitative graphics. |
| E = hf and K_max = hf − φ appear after the viewer has watched the thing happen, as a tag, and are never read aloud. | The equation confirms the picture for people who want it. Nobody has to parse it to follow along. | Concept before notation. |
| Electrons are always yellow dots. Holes are always pink rings. Fixed ions are squares with a sign (teal +, orange −). Photons are squiggles colored by wavelength. An electron never takes the color of the photon that freed it. | One code for the whole video means nothing has to be relearned. The last rule is also the physics: the electron carries no record of the color, which is why the chip sees in gray. | Consistent visual vocabulary; color used as information only. |
| Flat square lattice for silicon in A and B. | Every atom shows its four bonds and both electrons in each. The real crystal is tetrahedral (version C shows it). | Simplify the geometry, keep the counting right. |
| Doping scene shows the spare electron and the hole next to the dopant that made them, plus a note: "real chips: about 1 impurity per million atoms (exaggerated here)". | Charge neutrality is visible, and we admit the exaggeration on screen. | Be honest about simplifications. |
| The field drawn twice: arrows in the depletion zone, then the same thing as a hill. | The arrows are correct but abstract. A ball rolling downhill is the intuition. | Dual representation. |
| The bucket. A pixel's well fills with dots and a big counter counts them. | "How bright" becomes "how many", which is what the rest of the video needs. | Concrete metaphor for an abstract quantity. |
| Depth chart beside the pixel showing where each photon stopped. | Blue stops near the surface and red goes deep. It also shows that absorption is a spread and not a fixed depth. | Show the distribution, not just the average. |
| Gray noisy photo before the color one. | The viewer sees the problem (no color) before the fix (filters). | Problem before solution. |
| The sample photo is a balloon scene drawn by our code. | No stock or online images are allowed. Balloons give large flat areas of red, green and blue, so the mosaic is easy to see. | Pick the example that makes the idea obvious. |
| Bayer tile built up one tile at a time, then counted: 25 / 50 / 25 %. | The viewer counts with us. | Step-by-step build. |
| Demosaicing shown on real numbers from the picture: (218 + 182) / 2 = 200. | "The camera estimates from neighbors" is vague until you see one average. | Worked example. |
| Readout as five numbered steps with a pill that lights for the current step, and a voltage trace beside the circuit. | The order matters and the trace shows the drop that the words describe. | Sequence made explicit; link picture to graph. |
| One converter under each column, a ramp and a counter. | "Analog to digital" becomes counting until a line is crossed. | Mechanism over jargon. |
| End on the quiz card again. | Closes the loop from the first five seconds. | Callback; recency. |
| Headings and statements are 40 px or larger at 1080p; secondary labels (chapter tag, slider labels, second line of a citation) are 27–34 px; the credits source list is smaller. Dark background, off-white text. | Has to be readable from the back of a classroom on a projector. | Legibility. |
| Two lower-thirds: Einstein (1905) and Fossum & Hondongwa (2014), on screen while Marc says them. | Oral citations are easy to miss. | Credit sources where they are used. |

## What differs between the versions

**A, "3b1b".** Flat 2D on a near-black background. No camera movement, no glow apart from the particles. Nothing on screen that isn't information. Best choice if the room projector is dim or washed out.

**B, "motion design".** The same drawings and timing as A, with a finish added in `scivid/fx.py`: a lit backdrop whose tint changes with the chapter, dust at three depths, a slow floating camera with parallax, a soft shadow under the drawing, bloom on bright elements, vignette and grain. None of it adds or removes information. The camera drift is small on purpose so labels stay readable.

**C, "3D".** Blender scenes replace the 2D drawing where depth helps: the hook (phone, lens, sensor) and chapter 2 (zoom from the phone through the chip and a pixel into the crystal, the bond breaking, doping, the junction, then back out to one pixel and the array). The crystal is the real diamond-cubic lattice at the right spacing relative to the pixel, seen down the [110] direction so the bonds read as zig-zag chains. Labels, counts and citations are drawn in 2D on top, with the same words as A and B. The rest of the video uses the B finish.

What was cut from C: the filter stack (s11), the Bayer and demosaic scenes, and all of the readout (s13–s15) are not in 3D. They are diagrams and graphs, and a 3D camera would have made them harder to read. The brief's "back out for readout" is done as far as the pixel array; the readout circuit itself stays 2D.

## Deliberate simplifications

Each of these is simplified, and none shows something false.

1. **Photon as a short wave packet.** Real photons are not little squiggles. The packet keeps the wavelength visible. Wavelengths are to scale against each other, not against the lamp or the atoms.
2. **Beam vs. packets.** The continuous beam in chapter 1 and the packets in chapter 2 are drawn at different length scales.
3. **Sodium plate.** We use sodium (φ = 2.46 eV) so that blue works and red doesn't. Green (2.25 eV) also fails on sodium and gets a cross on screen. The narration only mentions blue and red.
4. **K_max.** All electrons leave at the same speed in the animation. Real ones come out with a range of energies up to K_max.
5. **Flat lattice (A, B).** Silicon is tetrahedral. The 2D grid keeps four bonds per atom and two electrons per bond.
6. **Band gap as "breaking a bond".** The 1.12 eV gap is drawn as the energy to free one bond electron. Silicon's indirect gap and phonons are left out.
7. **Extra photon energy.** A 2.25 eV photon has more than the 1.12 eV needed. The rest becomes heat. Not shown.
8. **Doping level.** About one impurity in six atoms on screen, about one in a million in a real chip. The on-screen note says so.
9. **Junction drawn side by side.** In a real pixel the n region sits inside p-type silicon, as the pixel side view shows. The left/right layout is only for the explanation.
10. **Hill.** Drawn so both carriers visibly "go where they want": the electron rolls down to the n side, the hole rises to the p side.
11. **Absorption depths.** 1/e depths of 0.4, 1.5 and 3.3 µm for 450, 550 and 650 nm are round values. Photons stop at random depths drawn from the exponential.
12. **Pinned photodiode.** Named and credited, not explained. The p+ pinning layer is one line at the surface.
13. **Electron counts.** Tens of electrons per pixel so they can be counted. Real pixels hold thousands.
14. **Filters.** Each filter passes its own color and blocks the others completely. Real filters overlap. Microlenses are drawn but not explained.
15. **Demosaicing.** Shown as the average of two or four neighbors. Real cameras use smarter methods.
16. **Readout.** Four transistors are reduced to a gate, a reset switch and an amplifier. Row select is implied by the "this row" highlight.
17. **"Cancels most of the noise."** The picture shows only the reset offset cancelling, which is the main thing correlated double sampling removes.
18. **ADC.** Single-slope ramp with one comparator per column. The ramp is drawn crossing the stored pixel signal. Count range 0–255 for readability.
19. **Blue.** 450 nm renders as violet-blue on an sRGB screen. We kept the true hue.
20. **Credits.** Source titles are shortened in the roll. Full references are in `SOURCES.md`.

## Tools

Everything is rendered from code in this folder: a small 2D renderer written for this video (Python, Skia) for A and B, and a Blender Python script for the 3D scenes in C. No AI image or video generators, no stock footage, no downloaded graphics. The typeface is Avenir Next, which ships with macOS.
