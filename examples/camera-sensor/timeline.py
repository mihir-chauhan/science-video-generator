"""Single source of truth for timing and narration.

Every version (A, B, C) reads scene boundaries and cue times from here, so the
three cuts stay frame-compatible. Times are absolute seconds from 0:00.
"""

TITLE = "How a Camera Sensor Works"
SLUG = "camera-sensor"              # file name stem for the rendered videos
TARGET = (240, 300)                 # the assignment's limits for the whole video, seconds
HANDLE = 3.0                        # seconds of handle on each side of every scene clip

# motion finish: backdrop colour per chapter; the floating camera settles for the credits
TINTS = {0: "#3b5bdb", 1: "#6b5cff", 2: "#2bb5a8", 3: "#4fbf6b", 4: "#e0a030"}
CAMERA_STILL_FROM = 260.0

# hybrid finish: Blender frames (blender/c3d.py) replace the 2D drawing in these ranges.
# Each range is (fade-in start, fade-in end, fade-out start, fade-out end).
HYBRID = dict(frames="out/3d", overlay="scenes.c_overlay",
              ranges=[(15.5, 16.1, 20.7, 21.2), (89.9, 90.6, 154.9, 155.5)])

# (id, name, start, end, chapter, chapter title)
SCENES = [
    ("s01", "hook",      0.0,   25.0,  0, ""),
    ("s02", "wave",      25.0,  36.0,  1, "The puzzle"),
    ("s03", "surprises", 36.0,  54.0,  1, "The puzzle"),
    ("s04", "wavefail",  54.0,  63.5,  1, "The puzzle"),
    ("s05", "photons",   63.5,  90.0,  1, "The puzzle"),
    ("s06", "lattice",   90.0,  111.0, 2, "Light into electrons"),
    ("s07", "doping",    111.0, 122.0, 2, "Light into electrons"),
    ("s08", "junction",  122.0, 136.0, 2, "Light into electrons"),
    ("s09", "bucket",    136.0, 150.0, 2, "Light into electrons"),
    ("s10", "array",     150.0, 164.0, 3, "Seeing color"),
    ("s11", "bayer",     164.0, 185.5, 3, "Seeing color"),
    ("s12", "demosaic",  185.5, 200.0, 3, "Seeing color"),
    ("s13", "readout",   200.0, 219.5, 4, "Reading the numbers"),
    ("s14", "adc",       219.5, 232.5, 4, "Reading the numbers"),
    ("s15", "rows",      232.5, 243.0, 4, "Reading the numbers"),
    ("s16", "conclusion", 243.0, 260.0, 0, ""),
    ("s17", "credits",   260.0, 275.0, 0, ""),
]
TOTAL = SCENES[-1][3]

# headings for the generated script and beat sheet
SCENE_TITLES = {
    "s01": "Hook", "s02": "Light as a wave", "s03": "Three surprises", "s04": "Why the wave picture fails",
    "s05": "Einstein's photons and the token", "s06": "Inside silicon: a photon breaks a bond",
    "s07": "Doping", "s08": "The junction and its field", "s09": "The pixel as a bucket",
    "s10": "One pixel to millions; grayscale", "s11": "The stack and the Bayer mosaic", "s12": "Demosaicing",
    "s13": "Reading one pixel", "s14": "One converter per column", "s15": "Row after row",
    "s16": "Conclusion", "s17": "Rolling credits",
}

# Narration cues: (start, end, text). The narrator records against these.
CUES = [
    # s01 hook
    (0.5,   4.5,   "Quick quiz: what did Einstein win his Nobel Prize for?"),
    (5.0,   8.0,   "Relativity? E equals m c squared?"),
    (8.3,   9.3,   "Nope."),
    (9.6,   15.2,  "It was for explaining how light knocks electrons loose from metal. That's the photoelectric effect."),
    (15.6,  21.0,  "You used it this morning. Every photo your phone takes starts with light freeing electrons."),
    (21.3,  24.8,  "So how did that end up inside your phone's camera?"),
    # s02 wave
    (25.2,  32.6,  "In the eighteen hundreds, physicists agreed light was a wave. Color was its wavelength, long for red, short for blue."),
    (33.0,  35.8,  "Shine it on metal, and electrons pop out."),
    # s03 surprises
    (36.2,  38.6,  "But the results had three surprises."),
    (39.0,  43.0,  "One: electrons come out instantly, even in dim light."),
    (43.5,  47.8,  "Two: brighter light gives more electrons, not faster ones."),
    (48.2,  53.8,  "Three: color matters. Blue light frees electrons. Red never does, no matter how bright."),
    # s04 wave fails
    (54.1,  55.8,  "A wave can't do that."),
    (56.0,  63.3,  "A bigger wave carries more energy, so bright red light should work, and dim light should just need time."),
    # s05 photons
    (63.7,  71.7,  "In his 1905 paper in Annalen der Physik, Albert Einstein proposed that light arrives in packets of energy, now called photons."),
    (72.0,  75.0,  "Think of each photon as an arcade token."),
    (75.2,  79.1,  "Color sets what it's worth. Blue is worth more than red."),
    (79.3,  83.8,  "Freeing an electron costs a fixed fee, and you can't combine tokens."),
    (84.0,  88.2,  "One blue token pays. A pile of red tokens never does."),
    (88.3,  89.9,  "Brightness is just more tokens."),
    # s06 lattice
    (90.3,  94.6,  "A camera sensor uses the same trick, inside a silicon crystal."),
    (94.9,  98.4,  "Each silicon atom bonds to four neighbors by sharing electrons."),
    (98.7,  106.0, "A visible photon has enough energy to break one bond, leaving a free electron and a gap called a hole."),
    (106.3, 110.8, "Infrared beyond eleven hundred nanometers doesn't have enough, so it goes straight through."),
    # s07 doping
    (111.2, 113.8, "Left alone, the two would snap back together."),
    (114.0, 116.4, "So engineers add a few impurity atoms."),
    (116.6, 118.9, "Phosphorus brings a spare electron."),
    (119.1, 121.9, "Boron is one short, which leaves a hole."),
    # s08 junction
    (122.2, 130.0, "Where the two kinds meet, electrons and holes cross and cancel. That creates a thin zone with a built-in electric field."),
    (130.3, 135.8, "That field sweeps each freed electron to one side and its hole to the other."),
    # s09 bucket
    (136.2, 146.2, "In a 2014 review, Eric Fossum and Donald Hondongwa describe an improved version of this junction, the pinned photodiode. It's the light detector in most camera sensors."),
    (146.5, 149.8, "Each pixel is a bucket: more light, more electrons."),
    # s10 array
    (150.3, 155.2, "Zoom out, and your sensor is millions of these buckets in a grid."),
    (155.5, 157.8, "But a bucket only counts electrons."),
    (158.0, 163.8, "It can't tell which color of photon freed them, so the chip sees in grayscale."),
    # s11 bayer
    (164.3, 170.8, "The fix is a mosaic of color filters, with one small filter over each pixel."),
    (171.1, 174.9, "Each filter lets its own color through and absorbs the rest."),
    (175.2, 181.0, "It's called the Bayer pattern: one red, two green, one blue, repeated across the chip."),
    (181.2, 185.3, "Green gets double because our eyes are most sensitive to it."),
    # s12 demosaic
    (185.8, 190.0, "Now each pixel records one color and misses the other two."),
    (190.3, 199.0, "The camera estimates the missing colors from neighboring pixels, a step called demosaicing, and the mosaic becomes a full-color picture."),
    # s13 readout
    (200.3, 202.8, "Last step: turning charge into numbers."),
    (203.1, 208.0, "Each pixel has a small capacitor. It's reset, and its voltage is read."),
    (208.3, 213.5, "Then the bucket's electrons move onto it, and the voltage is read again."),
    (213.7, 215.9, "More electrons mean a bigger drop."),
    (216.1, 219.3, "Subtracting the two readings cancels most of the pixel's noise."),
    # s14 adc
    (219.8, 223.0, "Each column of pixels ends in a converter."),
    (223.3, 232.3, "A ramp voltage climbs steadily while a counter runs. When the ramp reaches the pixel's signal, the counter stops, and that count is the pixel's number."),
    # s15 rows
    (232.8, 242.8, "Every column works at once, so a whole row is converted together. Then the next row, and the next, until the picture is a grid of numbers."),
    # s16 conclusion
    (243.3, 247.3, "So a camera sensor is millions of tiny photoelectric detectors."),
    (247.5, 253.5, "Pixels turn light into electrons, filters sort the color, and circuits turn electrons into numbers."),
    (253.7, 256.0, "Solar panels use the same junction."),
    (256.3, 259.8, "Not bad for a Nobel Prize that wasn't about relativity."),
]
