# Camera Shelf: design

One screen. You hold a real old camera, its back towards you, in a real place. The picture is live in its finder or
screen. Press the shutter, hear it, get a photo that looks like that camera's. Put it back on the shelf, take another.

The floor: use openly published colour maps; a fullscreen realistic
camera with a preview; change to other cameras in 3D; take pictures; store the photos; everything looks realistic, and
the photo really looks like it came from that camera.

## First ten seconds
A camera's back fills the screen, lit by the real light of the place behind it, and moves a little like something in
your hands. Its finder is live. One big shutter button. No splash, no camera permission yet: you start in a real place
(Poly Haven HDR panoramas) that you look around by dragging. "Use my camera" swaps the place for the real world.

## Views
1. **In hand**: the camera's back, the place softly out of focus behind it.
2. **At your eye / close to the screen**: tap the finder. The eye really travels to the eyepiece; the picture opens up to
   the full width, with the camera's own frame lines. Tap again to lower it.
3. **The shelf**: the six cameras on an oak board, facing you. Swipe, tap one: it comes off the shelf and turns round.
4. **Photos**: finished prints, slides and instant photos on a table. Open, save, change film (the light is kept,
   like a negative), delete.

## The cameras (kinds everybody has seen, designs our own)
| id | Kind | Frame | Finder | Films | Character |
|---|---|---|---|---|---|
| compact | 1990s autofocus 35 mm | 36 × 24, 35 mm lens | small optical, lamps | Warm 200, Everyday 400, Green 400, Night 800 | flash, orange date, slight vignette |
| oneuse | single-use | 36 × 24, 32 mm plastic lens | plastic window | Everyday 400, Green 400 | soft corners, colour fringes, fixed exposure, flash |
| twin | twin-lens reflex | 56 × 56, 80 mm | ground glass, mirrored | Mono 400, Portrait 400, Vivid 100 | big negative: smooth, fine grain |
| instant | instant camera | 62 × 46 → photo comes out | optical with circle | Instant | soft, milky blacks, develops in your hand |
| digital | 2003 pocket digital | 4:3, 7.7 mm lens | LCD | (own sensor model) | hard highlights, smear, noise, sharpening, JPEG |
| rangefinder | 1950s rangefinder | 36 × 24, 50 mm | bright frame lines | Slide 64, Slide 100, Slide 50, Portrait 400, Cinema 500 | sharp, slides in mounts |

Not in this round: movie cameras, half-frame, 3D, fisheye.

## How a photo is made (the order real light takes)
scene light (HDR) → lens (field softness, fringes, distortion, vignette, flash) → glow and halation in the film base →
**map A: light → dye density on the negative** → grain added to the density. Only Cinema 500, Slide 100 and Mono 400
have a grain curve of their own; the other films borrow one (Kodak 5207, Slide 100) with a strength set by eye → **map B: density → print paper / slide / instant picture** → date, border, mount.
Maps come from the film makers' published datasheets through `spectral_film_lut` (MIT). The digital camera has no
published map: its look is our own model.

## Layouts
- Phone portrait: 35 mm cameras and the digital are held upright (the photo is upright too); bar at the bottom.
- Phone landscape, laptop, big screens: held level; the bar moves to the right side on short screens.
- A "turn" button flips between upright and level.

## Words
Names only: camera name, film name, place name. No taglines. Errors in one plain sentence.

## Sound
Real CC0 recordings: shutter, wind, motor, flash whine, beep. On by default after the first tap, button top right.
