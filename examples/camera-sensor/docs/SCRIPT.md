# How a Camera Sensor Works: narration script

638 words, 4:19.8 of narration, video length 4:35.0.
Timecodes are where each line starts in the video. `narration.srt` has the same lines with start and end times.

## 0:00.0–0:25.0  Hook

**0:00.5**  Quick quiz: what did Einstein win his Nobel Prize for?  
**0:05.0**  Relativity? E equals m c squared?  
**0:08.3**  Nope.  
**0:09.6**  It was for explaining how light knocks electrons loose from metal. That's the photoelectric effect.  
**0:15.6**  You used it this morning. Every photo your phone takes starts with light freeing electrons.  
**0:21.3**  So how did that end up inside your phone's camera?  

## 0:25.0–0:36.0  Light as a wave

**0:25.2**  In the eighteen hundreds, physicists agreed light was a wave. Color was its wavelength, long for red, short for blue.  
**0:33.0**  Shine it on metal, and electrons pop out.  

## 0:36.0–0:54.0  Three surprises

**0:36.2**  But the results had three surprises.  
**0:39.0**  One: electrons come out instantly, even in dim light.  
**0:43.5**  Two: brighter light gives more electrons, not faster ones.  
**0:48.2**  Three: color matters. Blue light frees electrons. Red never does, no matter how bright.  

## 0:54.0–1:03.5  Why the wave picture fails

**0:54.1**  A wave can't do that.  
**0:56.0**  A bigger wave carries more energy, so bright red light should work, and dim light should just need time.  

## 1:03.5–1:30.0  Einstein's photons and the token

**1:03.7**  In his 1905 paper in Annalen der Physik, Albert Einstein proposed that light arrives in packets of energy, now called photons.  
**1:12.0**  Think of each photon as an arcade token.  
**1:15.2**  Color sets what it's worth. Blue is worth more than red.  
**1:19.3**  Freeing an electron costs a fixed fee, and you can't combine tokens.  
**1:24.0**  One blue token pays. A pile of red tokens never does.  
**1:28.3**  Brightness is just more tokens.  

## 1:30.0–1:51.0  Inside silicon: a photon breaks a bond

**1:30.3**  A camera sensor uses the same trick, inside a silicon crystal.  
**1:34.9**  Each silicon atom bonds to four neighbors by sharing electrons.  
**1:38.7**  A visible photon has enough energy to break one bond, leaving a free electron and a gap called a hole.  
**1:46.3**  Infrared beyond eleven hundred nanometers doesn't have enough, so it goes straight through.  

## 1:51.0–2:02.0  Doping

**1:51.2**  Left alone, the two would snap back together.  
**1:54.0**  So engineers add a few impurity atoms.  
**1:56.6**  Phosphorus brings a spare electron.  
**1:59.1**  Boron is one short, which leaves a hole.  

## 2:02.0–2:16.0  The junction and its field

**2:02.2**  Where the two kinds meet, electrons and holes cross and cancel. That creates a thin zone with a built-in electric field.  
**2:10.3**  That field sweeps each freed electron to one side and its hole to the other.  

## 2:16.0–2:30.0  The pixel as a bucket

**2:16.2**  In a 2014 review, Eric Fossum and Donald Hondongwa describe an improved version of this junction, the pinned photodiode. It's the light detector in most camera sensors.  
**2:26.5**  Each pixel is a bucket: more light, more electrons.  

## 2:30.0–2:44.0  One pixel to millions; grayscale

**2:30.3**  Zoom out, and your sensor is millions of these buckets in a grid.  
**2:35.5**  But a bucket only counts electrons.  
**2:38.0**  It can't tell which color of photon freed them, so the chip sees in grayscale.  

## 2:44.0–3:05.5  The stack and the Bayer mosaic

**2:44.3**  The fix is a mosaic of color filters, with one small filter over each pixel.  
**2:51.1**  Each filter lets its own color through and absorbs the rest.  
**2:55.2**  It's called the Bayer pattern: one red, two green, one blue, repeated across the chip.  
**3:01.2**  Green gets double because our eyes are most sensitive to it.  

## 3:05.5–3:20.0  Demosaicing

**3:05.8**  Now each pixel records one color and misses the other two.  
**3:10.3**  The camera estimates the missing colors from neighboring pixels, a step called demosaicing, and the mosaic becomes a full-color picture.  

## 3:20.0–3:39.5  Reading one pixel

**3:20.3**  Last step: turning charge into numbers.  
**3:23.1**  Each pixel has a small capacitor. It's reset, and its voltage is read.  
**3:28.3**  Then the bucket's electrons move onto it, and the voltage is read again.  
**3:33.7**  More electrons mean a bigger drop.  
**3:36.1**  Subtracting the two readings cancels most of the pixel's noise.  

## 3:39.5–3:52.5  One converter per column

**3:39.8**  Each column of pixels ends in a converter.  
**3:43.3**  A ramp voltage climbs steadily while a counter runs. When the ramp reaches the pixel's signal, the counter stops, and that count is the pixel's number.  

## 3:52.5–4:03.0  Row after row

**3:52.8**  Every column works at once, so a whole row is converted together. Then the next row, and the next, until the picture is a grid of numbers.  

## 4:03.0–4:20.0  Conclusion

**4:03.3**  So a camera sensor is millions of tiny photoelectric detectors.  
**4:07.5**  Pixels turn light into electrons, filters sort the color, and circuits turn electrons into numbers.  
**4:13.7**  Solar panels use the same junction.  
**4:16.3**  Not bad for a Nobel Prize that wasn't about relativity.  

## 4:20.0–4:35.0  Rolling credits

_(no narration)_
