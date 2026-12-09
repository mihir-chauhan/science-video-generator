# Physics audit, versions A, B and C

Audited on 2026-12-05, against the source as it stood at 16:07 (latest edits: `src/blender/c3d.py` 15:54:26; `src/engine/fx.py`, `s10_array.py`, `s12_demosaic.py`, `s15_rows.py` 15:57:30, which only added a bloom constant). This replaces the earlier audit, which was written against older code.

What was checked:

- **Version A.** Every scene file, `rig.py`, `lattice.py`, `photo.py`, `common.py`, `engine/kit.py`, `physics.py`, `timeline.py`. 59 frames were re-rendered from the current source and read. Every number below was recomputed by running the scene modules.
- **Version B.** Same scene code as A with a finish applied in `engine/fx.py` (slow camera drift, bloom, vignette, grain, backdrop tint, a highlight on each electron). The finish changes no position, count, label or colour code. Six B frames were rendered to confirm (0:47, 1:26.4, 2:12.6, 2:23, 2:53, 3:48). **One audit covers A and B.**
- **Version C.** The story logic in `c3d.py` `update()` and the overlay in `c_overlay.py`. The final 3D frames for 1:30–2:35 were not on disk (see C-U1), so 18 stills were rendered from the current `c3d.py` into a scratch folder, and 10 of them were composited with the current overlay and finish.

Result:

- **A and B: 1 FAIL (minor), 0 UNVERIFIED.** No wrong number, sign, direction or order.
- **C: 4 FAIL, 1 UNVERIFIED.**
- Of the earlier findings, F1, F2, R1, R2, R3, R4 are fixed. R5 is fixed in A and B, open in C. R6, R7, R8 are partly open. R9 stands as a note.

Constants used: hc = 1239.84 eV·nm, φ(Na) = 2.46 eV, E_g(Si) = 1.12 eV.

Times are video time in seconds, with m:ss in the scene column. "frame 52.5" means the frame at 52.5 s.

## Per-scene table (versions A and B)

| Scene | Time | Claim shown | Value computed | Verdict | Evidence |
|---|---|---|---|---|---|
| s01 hook | 0:09–0:15 | Blue light on a "sodium plate" frees electrons; "Nobel Prize in Physics, 1921" | 1239.84/450 = 2.755 eV > 2.46 eV, so blue works on sodium | PASS | `s01_hook.py:108`; frame 12.5 |
| s01 hook | 0:16–0:21 | Red, green and blue photons each leave one yellow electron in a pixel | One photon, one electron. Electron drawn with `kit.electron`, never the photon colour | PASS | `s01_hook.py:86`; frame 18.5 |
| s02 wave | 0:28–0:33 | Three waves labelled 650 / 550 / 450 nm with measuring brackets | 0.5 px/nm for all three: 325, 275, 225 px. Ratio 650:550:450. Same amplitude, same travel speed | PASS | `s02_wave.py:9`, `:47`; frame 31 |
| s02 wave | 0:33–0:36 | Plate is labelled "sodium plate" from its first appearance | Blue (2.755 eV) clears 2.46 eV | PASS | `rig.py:77`; frame 34.5 |
| s03 surprises | 0:39–0:43 | Dim blue light, stopwatch reads 0.00 s, electron leaves when the light arrives | First photon forced at switch-on (39.6 s). Travel time 624.7 px / 700 px/s = 0.89 s. Electron leaves in the arrival frame | PASS-with-simplification | `rig.py:203`, `s03_surprises.py:53`; frame 41 |
| s03 surprises | 0:43–0:48 | Brightness 0.15 → 1.0. "electrons per second" bar rises, "speed of each electron" bar does not move | Measured photon rate: 1.0 /s at brightness 0.15, 9.0 /s at 1.0. Speed bar = √(0.295/0.803) = 0.606, no brightness term. Screen speed 420 px/s for every blue-freed electron | PASS | `rig.py:52`, `:159`; `s03_surprises.py:19`; frame 47 |
| s03 surprises | 0:51.2 | Colour steps from 450 to 650 nm (no slide) | Threshold 1239.84/2.46 = 504 nm. No photon is emitted between 450 and 504 nm during the step (checked the event list) | PASS | `rig.py:198` |
| s03 surprises | 0:52.09–0:52.73 | Meter reads "speed of each electron: none" and the rate bar is empty | 9 electrons are in flight at 52.1 s, 7 at 52.3, 5 at 52.5, 1 at 52.7, 0 at 52.9. They were freed by blue light before the red front reached the plate | **FAIL (minor)** | `s03_surprises.py:15–21`; frame 52.5. See A-F1 |
| s03–s04 | 0:53.0–1:00.0 | Red X, "no electrons", brightness at maximum | 1239.84/650 = 1.907 eV < 2.46 eV. No electron on screen from 52.9 s to 60.0 s (list empty at 53.0, 53.5, 54, 55, 56, 58, 60) | PASS | `s03_surprises.py:60–63`, `s04_wavefail.py:30–33`, `rig.py:157`; frames 53.6, 57 |
| s04 wavefail | 0:56–1:00 | Red wave grows, "wave energy" meter fills, still no electrons | Meter = brightness. Wave height = 34·√brightness px, so energy ∝ amplitude² | PASS | `rig.py:105`, `s04_wavefail.py:38–41`; frame 57 |
| s04 wavefail | 1:00–1:03 | "dim light needs time" struck out; stopwatch 0.00 s; dim blue light on again | No delay. Forced first photon at 61.0 s | PASS-with-simplification | `s04_wavefail.py:45–52`; frame 61.5 |
| s05 photons | 1:03–1:12 | Wave becomes packets labelled "photon"; Einstein (1905), Ann. Phys. 17, 132–148 | Packet carrier 0.07 px/nm, same envelope for every photon. Beam wave was 0.22 px/nm, so the drawn wavelength shrinks 3.1× in the cross-fade | PASS-with-simplification | `kit.py:14`, `rig.py:65`; frame 68. See R8 |
| s05 photons | 1:15–1:19 | Token bars 1.91 / 2.25 / 2.76 eV, "E = hf" | 1239.84/650 = 1.907; /550 = 2.254; /450 = 2.755. Bars 150 px/eV: 286, 338, 413 px | PASS | `s05_photons.py:10`, `:21–31`; frame 80 |
| s05 photons | 1:19 on | "escape fee φ = 2.46 eV" on a "sodium plate" | OpenStax Table 6.1 value. Fee line at 2.46 × 150 = 369 px | PASS | `physics.py:15`, `s05_photons.py:42` |
| s05 photons | 1:24–1:26 | Blue gets a tick, green and red get an X | 2.755 > 2.46; 2.254 < 2.46; 1.907 < 2.46 | PASS | `s05_photons.py:33–37`; frame 84.6 |
| s05 photons | 1:24.8 on | "K_max = hf − φ = 2.76 − 2.46 = 0.30 eV", "left over: its kinetic energy" | 2.755 − 2.46 = 0.295, rounds to 0.30. Written with subscript max | PASS | `s05_photons.py:51–54`; frame 86.4 |
| s05 photons | 1:25.2–1:27.3 | Bright red tokens bounce off; "turned away" from 87.2 s to 88.5 s | No red-freed electron exists in the code. Screen is clear of electrons from 87.05 s to 88.5 s. Before that (86.09–87.03 s) red tokens land while up to 5 blue-freed electrons are still in flight | PASS-with-simplification | `s05_photons.py:94–97`, `rig.py:137`; frames 86.4, 87.6. See N1 |
| s05 photons | 1:28–1:30 | "Brighter = more tokens": more blue tokens, more electrons, same speed | Rate 5.45 /s at brightness 0.5, 5.9 /s over the short window at 1.0 (target 9 /s). Packet shape and electron speed unchanged | PASS | `rig.py:199`; frames 88.45, 89.6 |
| s06 lattice | 1:34–1:38 | "Four bonds per atom, two electrons each"; bonds counted 1 to 4 | Every atom drawn has four bonds (edge atoms get dashed stubs). Two dots per bond | PASS-with-simplification | `lattice.py:28–34`, `:75–79`; frame 97 |
| s06 lattice | 1:39–1:46 | Green photon "2.25 eV", "bond needs 1.12 eV". One electron leaves, pink ring at the gap | 2.254 > 1.12. One photon, one pair. One dim electron stays in the broken bond. Freed electron is yellow | PASS-with-simplification | `s06_lattice.py:69`, `:92–97`; frames 101.5, 104 |
| s06 lattice | 1:46–1:51 | "Infrared past 1,100 nm passes straight through"; "infrared 1,300 nm 0.95 eV" | 1239.84/1300 = 0.954 eV < 1.12. Cutoff 1239.84/1.12 = 1107 nm. Packet carrier 91 px against 45.5 px for red: to scale. Dull brick colour | PASS | `s06_lattice.py:58`, `:103–105`; frame 108.5 |
| s07 doping | 1:51–1:53 | Free electron returns to the hole; bond restored | Recombination at 113.3 s | PASS | `s07_doping.py:105–112`; frame 112.5 |
| s07 doping | 1:54–2:02 | "real chips: about 1 impurity per million atoms (exaggerated here)" | 5×10²² cm⁻³ × 10⁻⁶ = 5×10¹⁶ cm⁻³, a normal doping level | PASS | `s07_doping.py:17`; frame 115.5 |
| s07 doping | 1:54–1:59 | Phosphorus square appears with its spare electron beside it; the electron leaves and the square becomes P⁺ (teal) | Neutral before (5th electron parked on the atom from 114.2 s). After: fixed + and one free electron, net zero | PASS | `s07_doping.py:44`, `:79`; frames 115.5, 118 |
| s07 doping | 1:59–2:02 | Boron: one bond short (pink ring). A neighbouring bond electron hops in, square becomes B⁻ (orange). Ring moves bond to bond twice | Sign appears when the electron arrives (120.7 s). Each hop is between bonds that share an atom: (9,2), then (9,1) | PASS-with-simplification | `s07_doping.py:46–62`; frames 120.3, 120.9, 121.8 |
| s08 junction | 2:02–2:07 | n side left, p side right. Four pairs meet near the boundary and vanish | Before: 8 donors and 8 free electrons, 8 acceptors and 8 holes. After: 4 electrons, 4 holes | PASS | `s08_junction.py:18–23`, `:97–110`; frames 122.9, 125.5 |
| s08 junction | 2:07–2:16 | "depletion zone": four teal + squares on the n half, four orange − squares on the p half, no mobile carrier resting inside | Net +4 and −4. Bulk carriers stay at least 40 px outside: centre capped at XL − 190, wander radius 150 | PASS | `s08_junction.py:20–21`, `:38`, `:45`; frames 127.2, 129.5 |
| s08 junction | 2:08–2:16 | Three field arrows point left to right | From the + ions (n) to the − ions (p) | PASS | `s08_junction.py:89`; frame 129.5 |
| s08 junction | 2:11.5–2:16 | Green photon breaks a bond inside the zone. Electron goes left to the n side, hole right to the p side | Electron moves against the field, hole with it. Electron ends at least 94 px outside the zone on the n side, hole likewise on the p side. Bond is whole again 0.7 s after the hit. Hole glides, it does not hop | PASS-with-simplification | `s08_junction.py:85`, `:123–132`; frames 131.7, 132.6, 135.5. See R6 |
| s08 junction | 2:10–2:16 | "the field, drawn as a hill": low on the n side, high on the p side. "electron rolls to the n side", "hole rises to the p side" | The curve is the electron's potential energy: lower on the n side | PASS-with-simplification | `s08_junction.py:30–32`, `:139–146`; frame 135.5 |
| s09 bucket | 2:16–2:26 | Thin p layer at the surface, dashed n region below, p silicon; "pinned photodiode"; Fossum & Hondongwa (2014) | p⁺ / n / p. n region drawn from 0.23 to 1.99 µm (28 px and 243 px below the surface at 122 px/µm) | PASS-with-simplification | `s09_bucket.py:17`, `:64`; frame 140 |
| s09 bucket | 2:18–2:26 | Depth axis 0–5 µm; plot "where each photon stopped" | Exponential, 1/e depths 0.4 / 1.5 / 3.3 µm. Sampled: blue n=15, mean 0.32, max 0.87 µm; green n=9, mean 1.21, max 2.59 µm; red n=11, mean 4.06 µm, 5 pass out the bottom. Expected fraction absorbed in 5 µm: 100%, 96%, 78% | PASS | `physics.py:19`, `s09_bucket.py:32`; frames 143, 145.5 |
| s09 bucket | 2:18–2:30 | Each absorbed photon gives one yellow electron that moves into the n region. A pink ring drifts down and fades | Electrons to n, holes to p. The ring in the photon's colour starts at 22 px radius, clear of the 9 px electron | PASS-with-simplification | `s09_bucket.py:107–116`; frame 140 |
| s09 bucket | 2:26–2:30 | "Each pixel is a bucket for electrons"; counter climbs | 30 of 35 photons absorbed. Counter 22 at 146.8 s, 27 at 149.5 s, 28 at 150.0 s. Matches the dots | PASS | `s09_bucket.py:56–57`; frame 149.5 |
| s10 array | 2:30–2:35 | "a phone sensor has about 12 million" | Typical | PASS | `s10_array.py:115` |
| s10 array | 2:35–2:38 | Three buckets under the same light read 28, 29, 37; "same light, slightly different counts" | Poisson with mean 28. √28 = 5.29. Sample over the 96 × 64 grid: mean 27.99, s.d. 5.16 | PASS | `s10_array.py:16`, `:86`; frame 157 |
| s10 array | 2:38–2:44 | Red, green and blue photon each add one yellow electron (29, 30, 38). "The electron doesn't know the color". Grayscale picture | A pixel records how much light, not which colour | PASS | `s10_array.py:88`, `:106`; frames 160.5, 163 |
| s11 bayer | 2:44–2:55 | Side view, top to bottom: IR-cut filter ("over the whole sensor"), microlens, colour filter, silicon, "wiring behind" | y = 312 (filter sheet), lens dome ending at 480, 480–550, 550–820, 820–888. Light enters from the top. Back-illuminated order | PASS-with-simplification | `s11_bayer.py:12`, `:40–76`; frames 173, 174.3 |
| s11 bayer | 2:51–2:55 | Each filter passes its own colour. The other two stop inside the filter | A photon passes only if its wavelength equals the filter's | PASS-with-simplification | `s11_bayer.py:93–110`; frame 173 |
| s11 bayer | 2:52.6, 2:53.9 | Two infrared photons stop at the IR-cut filter | Drawn at 900 nm (1.378 eV > 1.12 eV, so silicon would detect it). Carrier 47 px against 34 px for red: to scale | PASS | `s11_bayer.py:29–30`, `:87`; frame 173 |
| s11 bayer | 2:55–3:01 | Tile R G / G B repeated; "red 25%, green 50%, blue 25%" | 8 × 6 grid: 12 R, 24 G, 12 B = 25%, 50%, 25% | PASS | `photo.py:140`, `s11_bayer.py:136`; frame 180 |
| s11 bayer | 3:01–3:05 | "how bright each color looks to the eye", "peak near 555 nm" | Plotted V(450, 550, 650) = 0.033, 0.994, 0.110. CIE: 0.038, 0.995, 0.107 | PASS | `physics.py:64–66`, `s11_bayer.py:161`; frame 184.5 |
| s12 demosaic | 3:06–3:10 | Raw mosaic and a 5 × 5 patch, one number per pixel, tile colour = filter colour | Patch read from the data: G204 R215 G46 R178 G11 / B183 G206 B36 G11 B7 / G206 R218 **G46** R182 G11 / B187 G211 B36 G11 B7 / G214 R226 G46 R190 G11. Matches the frame | PASS | `s12_demosaic.py:15`; frame 191 |
| s12 demosaic | 3:10–3:14 | "red here = (218 + 182) / 2 = 200"; "blue here = (36 + 36) / 2 = 36" | Left and right neighbours are red sites, above and below are blue sites. (218+182)/2 = 200. (36+36)/2 = 36. Full bilinear result at that pixel: 200.06, 45.62, 36.20 | PASS | `s12_demosaic.py:65–76`; frames 194.5, 196.5 |
| s12 demosaic | 3:15–3:20 | Mosaic wipes to the colour picture | Same bilinear rule over the whole mosaic | PASS | `photo.py:162` |
| s13 readout | 3:23–3:28 | Step 1 "reset": switch closes, leftover electrons leave, trace rises to the "reset level". Step 2 "read": "read 1" | Switch open again by 205.3 s. Read 1 at 206.6 s | PASS-with-simplification | `s13_readout.py:19`, `:22`, `:63`; frame 206. See N2 |
| s13 readout | 3:28–3:33 | Step 3 "move": gate lifts, 40 electrons move to the capacitor, trace falls. Step 4 "read again": "read 2" | Electrons arrive by 210.75 s, gate shut at 211.0 s, read 2 at 212.0 s | PASS | `s13_readout.py:96–102`; frame 211 |
| s13 readout | 3:33–3:36 | "More electrons, bigger drop": 40 against 70 electrons | Drop = N × 0.010 of full scale × 440 px: 176 px and 308 px. 308/176 = 1.75 = 70/40 | PASS | `s13_readout.py:33`; frame 215 |
| s13 readout | 3:36–3:39 | Step 5 "subtract": "signal = read 1 − read 2"; "The reset offset cancels out." | Ghost traces with reset offsets +0.07 and −0.06 keep the same difference | PASS | `s13_readout.py:112–116`, `:145`; frame 218.8 |
| s14 adc | 3:39–3:43 | Six columns, six boxes "converter (ADC)" | One per column | PASS | `s14_adc.py:66–72`; frame 224 |
| s14 adc | 3:43–3:52 | "Count until the ramp reaches the pixel's signal". One shared ramp. Counters freeze at 51, 204, 117, 168, 87, 115 | Count = round(255 × signal). Signals 0.199, 0.802, 0.460, 0.657, 0.340, 0.451 give 51, 204, 117, 168, 87, 115. Larger signal, later stop, larger count. Fuller bucket, higher signal line | PASS | `s14_adc.py:26–27`, `:57`, `:89`; frames 228, 231.5 |
| s15 rows | 3:53–3:59 | Rows light up one after another. Each row's 12 numbers appear together | Row times 233.5, 234.4, 235.3, 236.2, 236.7, 237.2, 237.7, 238.2 s. Row 2 starts 51, 204, 117, 168, 87, 115: same as s14 | PASS | `s15_rows.py:13–14`; frame 237 |
| s15 rows | 3:59–4:03 | "The picture is a grid of numbers"; more pixels; "after demosaicing" | Raw = one number per pixel | PASS | frame 241 |
| s16 conclusion | 4:03–4:13 | Mixed-colour photons fall into buckets, every electron yellow; three recap panels | Thesis | PASS | `s16_conclusion.py:29–46`; frame 248 |
| s16 conclusion | 4:13–4:16 | Solar cell: thin n on top, p below, light from above. Electrons leave the n side, pass the lamp, return to the p side | Photo-electrons collect on the n side and flow n → load → p | PASS | `s16_conclusion.py:92–103`; frame 255.5 |
| s16 conclusion | 4:16–4:20 | "(d) The photoelectric effect", "Nobel Prize in Physics, 1921", "not for relativity" | As s01 | PASS | frame 257 |
| s17 credits | 4:20–4:35 | Source list | No physics claim. OpenStax §6.2 is in the list | PASS | `sources.py:67` |
| all | whole video | Electrons yellow (dim in bonds, bright when free). Holes pink hollow rings. Donors teal squares with +. Acceptors orange squares with −. Photons coloured by wavelength, infrared dull brick | All drawn through `engine/kit.py`. Version B adds a pale highlight to electrons and keeps every hue | PASS-with-simplification | `kit.py:68–116`; B frames 132.6, 143. See R7 |

### The one failure in A and B

**A-F1 (minor). s03, 52.09–52.73 s. The speed meter says "none" while electrons are in flight.**
The meter looks only at the light reaching the plate at that instant. When the red front arrives (52.09 s) it switches to "none" and empties the rate bar. Nine electrons freed by the earlier blue light are still on screen and take 0.64 s to fade. The physics is right. The frame contradicts itself, in the same way F1 did, for a shorter time. The "no electrons" label itself is clean: it appears at 53.0 s, after the last electron has gone.
Evidence: `s03_surprises.py:15–21`; frame 52.5 (5 electrons, readout "none").
Fix: keep the previous speed reading while `M.electrons(ta)` is not empty.

### New notes on A and B (not failures)

**N1. s05, 86.09–87.03 s.** Red tokens reach the plate while up to five blue-freed electrons are still in flight, and one bouncing red token crosses them (frame 86.4). No label contradicts it; "turned away" waits until 87.2 s. A viewer could still read it as red freeing electrons. Switching the lamp off for 0.9 s before the red tokens, or a shorter electron life, would remove it.

**N2. s13, 203.4–204.0 s.** Before the reset the trace sits at 0.50 with 6 leftover electrons on the capacitor. After the transfer it sits at 0.46 with 40 electrons. By the scene's own rule (0.010 per electron below the reset level 0.86) six electrons would read 0.80. Still monotonic, so not wrong, but the start level is arbitrary. `s13_readout.py:25–34`, `:90`.

**N3. s14 docstring** still says "pixel voltage" (`s14_adc.py:3`). Not on screen.

## Status of the earlier findings

| ID | Earlier finding | Status | Evidence |
|---|---|---|---|
| F1 | Electrons on screen next to "no electrons" (0:51.9–0:55.5), and next to "turned away" (1:26.3–1:27.2) | **Fixed.** The colour change is now a step, so no slow near-threshold electrons are made. "no electrons" appears at 53.0 s; the electron list is empty from 52.9 s to 60.0 s. "turned away" runs 87.2–88.5 s; the list is empty from 87.05 s to 88.5 s. A smaller leftover of the same kind is A-F1 | `rig.py:198`, `s03_surprises.py:60`, `s05_photons.py:94`; frames 53.6, 87.6, 88.45 |
| F2 | s14 called the rising level "pixel's voltage" | **Fixed.** Heading and label say "pixel's signal". Narration says "When the ramp reaches the pixel's signal" | `s14_adc.py:57`, `:89`; `timeline.py:96`; frame 228 |
| R1 | Plate labelled only "metal plate" | **Fixed.** "sodium plate" from the first appearance in s01 and s02 | `rig.py:77`, `s01_hook.py:108`; frames 12.5, 34.5 |
| R2 | "reference" used for two things | **Fixed.** s13 says "reset level", s14 says "ramp" | `s13_readout.py:63`, `s14_adc.py:84` |
| R3 | Infrared shown two ways | **Fixed.** s06 heading says "Infrared past 1,100 nm". s11 draws the blocked photons at 900 nm | `s06_lattice.py:58`, `s11_bayer.py:87` |
| R4 | "K = hf − φ" without max | **Fixed.** K_max with subscript | `s05_photons.py:51`; frame 86.4 |
| R5 | Phosphorus shown without its fifth electron | **Fixed in A and B.** The spare electron is parked on the atom from 114.2 s. **Still open in C** (see C-F3) | `s07_doping.py:79`; frame 115.5. C: `c3d.py:675`, `:899–901` |
| R6 | Broken bond in the depletion zone; hole glides; carriers outside the outline | **Partly fixed.** The bond is whole again 0.7 s after the hit. Still open: the hole ring glides instead of hopping in s08. Crossing carriers still wander up to 78 px below the bottom atom row, and one bulk electron reaches x = 82, left of the first atom at x = 180 | `s08_junction.py:85`, `:103–104`, `:128–131`; frame 122.9 |
| R7 | (a) Photon-coloured ring tight around the new electron. (b) Yellow sample markers | **(a) Fixed in A and B**: ring starts at 20–22 px, electron radius 9 px. **(b) Fixed**: markers use the foreground colour. Still open: s14 level lines and the "pixel's signal" label are electron yellow. In C the same effect as (a) is back (see C-N2) | `s09_bucket.py:107`, `s11_bayer.py:110`, `s13_readout.py:134`, `s14_adc.py:76`, `:89` |
| R8 | Wavelength changes when the wave becomes packets | **Still open.** 0.22 px/nm against 0.07 px/nm | `rig.py:65`, `kit.py:14`; frame 68 |
| R9 | φ = 2.46 eV is one of several tabulated values | **Stands as a note.** Value unchanged and cited in the code. OpenStax §6.2 is in the credits. No yes/no result depends on it | `physics.py:15`, `sources.py:67` |

Also changed since the earlier audit: the s10 heading "Every photon frees the same electron" is now "The electron doesn't know the color" (`s10_array.py:106`).

## Deliberate simplifications

Simplified, not wrong. None is presented as literal truth.

- **Flat square lattice** instead of 3D diamond. Four bonds per atom and two electrons per bond are kept for every atom drawn. Edge atoms get dashed stubs.
- **"bond needs 1.12 eV"** uses the band gap as a bond-breaking energy. The green photon's spare 1.13 eV becomes heat and is not shown.
- **Photon packets** are not to scale with atoms. Within each depiction the wavelengths are to scale with each other (0.5, 0.22 and 0.07 px/nm). See R8 for the one visible jump.
- **Display colours** are sRGB approximations. Infrared uses a dull brick stand-in.
- **Every above-threshold photon frees one electron.** Real metal yields are far below 1. In silicon it is close to true.
- **All photoelectrons leave at the K_max speed.** The equation says K_max.
- **First photon forced at switch-on** (s03, s04). In very dim light the first arrival is itself random. What is shown, correctly, is that there is no build-up time.
- **Below-threshold photons are drawn as reflected** ("turned away"). In reality most reflect and the rest heat the metal. No electron either way.
- **Dopant density exaggerated**, and stated on screen from 114.6 s to 136 s.
- **Boron arrives with four full bonds** for 0.8 s (119.1–119.9 s) before one bond electron is removed and the hole ring appears.
- **s08 hole glides** across the zone. Hopping is shown in s07.
- **"the field, drawn as a hill"** is the electron's energy, not the field strength.
- **Pinned photodiode** drawn as an n region under a thin p⁺ layer. Every electron made within 5 µm is collected, including those made below the n region. Holes just fade toward the p side.
- **Back-illuminated stack is schematic.** The n region sits next to the surface where light enters and the wiring is on the far side. Layer order is right.
- **Microlens does not bend the photons.** Colour filters pass only their exact wavelength.
- **Side view shows only an R G R G row.** The top view that follows shows the blue sites.
- **"Green gets double because eyes see it best"** is the short version of the luminance argument.
- **Readout** omits the row-select switch and shows the amplifier as one triangle. Narration says subtraction "cancels most of the pixel's noise"; the screen says, more exactly, "The reset offset cancels out."
- **ADC** is drawn as a ramp climbing to meet the signal magnitude. 8-bit counts. Count = round(255 × linear value).
- **Sample photo** is drawn by code. The mosaic, the numbers and the demosaiced picture are all computed from it.

## Version C (3D sections)

C uses Blender frames for 15.5–21.2 s (hook zoom) and 89.9–155.5 s (lattice, doping, junction, pixel, pull-back), with a 2D overlay for headings, labels and counts. Everything else in C is the version B picture, so the table above applies there.

Checked in `c3d.py` and on scratch renders from the current script:

| Item | Time | What C shows | Verdict | Evidence |
|---|---|---|---|---|
| Hook | 0:17.9–0:21 | Red, green and blue packets fall on the chip, each leaves one yellow electron | PASS | `c3d.py:306–322`; composite frame 20.5 |
| Four bonds | 1:35–1:38 | Diamond lattice seen along [110]. One atom ringed, its four bonds lit and numbered 1–4. Two electrons on every bond | PASS | `c3d.py:454`, `:496–504` (C_BONDS = 4); composite frame 97.5 |
| Pair creation | 1:39–1:53 | Green photon hits a bond. One bond electron becomes a free yellow electron. Pink ring at the empty slot. White flash, not photon-coloured. Pair recombines at 113.3 s | PASS | `c3d.py:838–855`; composite frame 104 |
| Infrared | 1:46–1:51 | 1,300 nm packet passes straight through. Carrier 2.36× the green one (1300/550) | PASS-with-simplification | `c3d.py:546–550`, `:859–864`; composite frame 108.5. See C-N1 |
| Phosphorus | 1:54–1:59 | Teal cube appears at 114.0 s with no sign and **no fifth electron**. The electron appears from nothing at 116.6 s. "+" at 117.5 s | **FAIL** | `c3d.py:675`, `:899–901`; raw frame 115.5. See C-F3 |
| Boron | 1:59–2:02 | Cube with one bond electron missing and a pink ring. A neighbour's bond electron hops in at 120.7 s and the "−" appears then. Ring hops twice toward +x | PASS (physics); colour fails, see C-F2 | `c3d.py:676`, `:692–719`, `:879`; frames 120.3, 121.9 |
| More dopants | 2:02.4–2:07 | 7 donors with 8 free electrons on the n side. 7 acceptors with 8 holes on the p side. Four pairs cross and cancel | **FAIL** | `c3d.py:524–527`, `:900`, `:923`; driver output at 124.5 s. See C-F4 |
| Depletion zone | 2:07–2:11 | Box of half-width 1.42 a. Inside: 3 donor cubes (x = −1.06, −0.35, −1.06) with +, 3 acceptor cubes (x = 1.06, 0.35, 0.35) with −. All 4 bulk electrons at x ≤ −1.62, all 4 bulk holes at x ≥ 1.62 | PASS | `c3d.py:510`, `:887–895`; raw and composite frames 129.5 |
| Field arrows | 2:08–2:16 | Three arrows from x = −0.62 to x = +0.6, cone tips toward +x: from the n side (+ ions) to the p side (− ions) | PASS | `c3d.py:565–572`; composite frame 129.5 |
| New pair in the zone | 2:11.5–2:13.4 | Electron goes to −x (n side), reaching x = −1.75. Hole goes to +x (p side) by five bond-electron hops, reaching x = 1.94 | PASS | `c3d.py:962–979`; frames 131.8, 132.6, 133.0 |
| After the sweep | 2:13.8–2:16 | The freed electron drifts **back into the depletion zone** and rests at x ≈ −0.75. The hole roams between x = 1.22 and 1.78, across the zone edge at 1.42 | **FAIL** | `c3d.py:974–978`, `:888`, `:893`; frame 135.2 (electron at x = −0.72). See C-F1 |
| Hill inset | 2:10–2:16 | Same hill as A: low on the n side | PASS-with-simplification | `c_overlay.py:20–44`; composite frame 133 |
| Ion and carrier colours | 1:59–2:16 | Donors cyan cubes with +. **Acceptors render yellow**, the same hue as electrons. Holes pink rings | **FAIL** | `c3d.py:437`, `fx.py:193–209`; composite frame 129.5. See C-F2 |
| Pixel side view | 2:16–2:30 | Light from above. n region 0.25–1.95 µm deep in every pixel. Wiring under the silicon. Depth ticks 0–5 µm are projected from the model and evenly spaced; the n region sits between 0.25 and 2 µm on that axis | PASS-with-simplification | `c3d.py:331`, `:351`, `:994`; composite frames 142, 148 |
| Absorption depth | 2:17–2:30 | Exponential draw per photon with the same 1/e depths. Sampled: blue n=10, mean 0.39 µm, max 1.29; green n=12, mean 2.12 µm, 2 pass through; red n=17, mean 4.19 µm, 5 pass through | PASS | `c3d.py:363`; driver output |
| Collection | 2:17–2:30 | One yellow electron per absorbed photon, moved into the n region. Pink ring drifts down and fades. Counter 8 at 142 s, 24 at 148 s, 27 at 149.9 s; matches the dots | PASS-with-simplification | `c3d.py:374–375`, `:784–793`; composite frames 142, 148. See C-N2 |
| Pull-back | 2:30–2:35 | Camera pulls back to the whole chip; "Millions of buckets in a grid" | PASS | `c3d.py:625–628`; raw frame 152.5 |

### Failures in C

**C-F1. 133.8–136.0 s. A mobile electron rests inside the depletion zone.**
After the field sweeps the new electron out to x = −1.75 (n side), the code sends it to `n_home(0)`, whose centre is x = −0.75 with a wander of ±0.28. The zone is |x| < 1.42. So the electron turns round, re-enters the zone against the story, and sits there until the scene ends. The overlay under it still says "electron rolls to the n side". The hole's roaming target `p_home(0)` is centred at x = 1.5 ± 0.28, so it also dips inside the edge.
Evidence: `c3d.py:978` and `:888`; `c3d.py:974` and `:893`; `c3d.py:510`. Frame 135.2: electron at x = −0.72 (overlay anchor x = 774 px, zone box 570–1340 px).
Fix: use a bulk home for both, for example `n_home(4)` and `p_home(4)`.

**C-F2. 119.1–136.0 s. Acceptor ions come out yellow, the electron colour.**
The acceptor material is the palette orange (#ff9e4a) with emission 1.3. Blender lighting takes the cube face to (255, 207, 111). The bloom pass then takes it to (255, 255, 130). Free electrons in the same frame are (255, 255, 182). The two read as the same colour. The shape (cube with a bar) still differs, but the colour code "electrons are the only yellow thing, boron is orange" is broken in C. Donors (cyan) and holes (pink) are fine.
Evidence: `c3d.py:437`, `fx.py:193–209`; pixel samples from the composite of frame 129.5; composite frame 121.9.
Fix: lower the acceptor emission, or use a darker orange base so it survives the bloom.

**C-F3. 114.0–116.6 s. Phosphorus without its fifth electron.**
This is the earlier R5, fixed in A and B but not in C. The cube is fully in by 114.8 s with four bonds, no sign and no extra electron. At 116.6 s an electron fades in from nothing next to it.
Evidence: `c3d.py:675` (T_P_IN 114.0, T_E2 116.6), `:899–901`; raw frame 115.5.
Fix: show electron 0 parked at `pp + (0.12, −0.1, 0.12)` from T_P_IN.

**C-F4. 122.4–125.0 s. One electron and one hole too many.**
`pick_sites` drops a site that is already taken, so only 3 depletion-zone donors and 3 depletion-zone acceptors exist. The carrier loops still make 4 zone electrons and 4 zone holes. Count on screen before the pairs cancel: 7 donors and 8 free electrons on the n side (net −1), 7 acceptors and 8 holes on the p side (net +1). After the four pairs cancel the books balance again: 7 − 4 = 3 bare donors.
Evidence: `c3d.py:524–527`, `:900`, `:923`. Site lists printed from the script: DZ_P 3, DZ_B 3, N_BULK 4, P_BULK 4; 8 electrons and 8 holes at 124.5 s.
Fix: pick a fourth free site on each side, or make three crossing pairs.

### Unverified in C

**C-U1. Final 3D frames for 92.9–155.6 s.**
At 16:06 `out/C/3d/` held frames 924–1277 (15.4–21.3 s) and 5388–5574 (89.8–92.9 s) only. The rest were still rendering. Everything above for 1:33–2:35 rests on stills rendered for this audit from `c3d.py` as saved at 15:54:26, composited with `fx.py` as saved at 15:57:30. If either file changes again, or the final frames differ, C needs a second look. The motion between the sampled times was read from the code, not watched.

### Notes on C (not failures)

**C-N1. Infrared colour.** The 1,300 nm packet uses #a8483c with emission 3 and renders as bright coral (frame 108.5). The 650 nm packets in the pixel scene render pale pink (frame 142). So in C the infrared packet looks redder than red light. The label "infrared 1,300 nm" is on screen at the time. A dimmer, greyer material would match A.

**C-N2. Photon-coloured sphere around the new electron.** At absorption in the pixel scene a filled, translucent sphere in the photon's colour grows from 0.08 to 0.38 µm around the 0.06 µm electron for 0.5 s (`c3d.py:396`, `:788`; raw frame 146). The electron itself stays yellow. This is the earlier R7(a) again, and stronger, because the sphere is filled.

**C-N3. Pinned layer.** C draws no separate p⁺ surface layer. The n region simply starts 0.25 µm down. The label still says "pinned photodiode".

**C-N4. Dopant note.** The "exaggerated here" note is hidden from 130.3 s while the dopant cubes stay on screen to 136 s (`c_overlay.py:89–91`).

**C-N5. Counts differ slightly between cuts.** C uses its own random draw for the pixel scene. Both cuts end the scene at 28 collected electrons, so the hand-over to s10 is consistent.

## Changes made after this audit (written by the animator, not the reviewer)

These have not been re-checked by the reviewer.

| Finding | Change | Where |
|---|---|---|
| A-F1 meter reads "none" while electrons are still in flight | The two meters now follow the electrons on screen and drop to zero 0.8 s after emission stops. Scene s03 was re-rendered for A and B. | `src/scenes/s03_surprises.py`, `meters()` |
| C-F1 photo-electron and hole come to rest inside the depletion zone | Both now park in the bulk, at x ≈ −2.3 and x ≈ +2.3 lattice constants (zone edge is ±1.42). | `src/blender/c3d.py`, second-hit block |
| C-F2 boron ions look yellow after bloom | Acceptor emission lowered from 1.3 to 0.55 and the base color set to a deeper orange, so it no longer clips toward yellow. Donor emission lowered to 0.8. | `src/blender/c3d.py`, `m_acc`, `m_donor` |
| C-F3 phosphorus shown without its fifth electron | The spare electron now appears with the phosphorus atom (114.5 s, was 116.6 s). | `src/blender/c3d.py`, `T_E2` |
| C-F4 one dopant missing on each side | `pick_sites` now takes the nearest free site and never drops one, so 8 donors match 8 electrons and 8 acceptors match 8 holes. | `src/blender/c3d.py`, `pick_sites()` |
| C-U1 final 3D frames not on disk | Still open until the C render finishes and its contact sheets are checked. | |
