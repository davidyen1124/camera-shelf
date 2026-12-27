# Camera Shelf

**[▶ Take one off the shelf: davidyen1124.github.io/camera-shelf](https://davidyen1124.github.io/camera-shelf/)** (yes, you may touch)

![The back of a silver pocket digital camera from 2003. Its tiny screen shows a Christmas tree, far too yellow. The real room is behind it, larger, free, and in better colour.](docs/readme/digital.jpg)

Your phone takes a perfect picture every time. In the dark, one-handed, while you're running for a bus. This website
fixes that.

Here are six old cameras. Pick one up, squint through its tiny window and press the button. Out comes a photo that is
grainy, a bit dark in the corners, and somehow better than the good one. The cameras are real 3D objects with
scratches, dirt and a view that is live in each camera's own finder. The film colours come from the graphs that film
makers printed in their data sheets. Somebody in a white coat measured all of it, so that your lunch could look like
1994.

| The shelf | Ten seconds of suspense | Please read the box |
| --- | --- | --- |
| ![Old cameras on an oak shelf, between rolls of film and an envelope of negatives. A button says Take it, which is also what everybody's uncle said about them.](docs/readme/shelf.jpg) | ![An instant photo of a Christmas tree, half developed and very blue. Somewhere, somebody is shaking it. It doesn't help.](docs/readme/instant.jpg) | ![The back of a yellow cardboard camera. The small print says to develop it before December 1995.](docs/readme/single-use.jpg) |

## The cameras

| Camera | What it does | What you should know |
| --- | --- | --- |
| **Pocket 35** | Prints today's date on the photo, in orange. | It's no longer a holiday picture. It's evidence. |
| **Instant** | The photo slides out upside down, turns over and develops while you watch. | Shaking it does nothing. It never did. |
| **Digital 2003** | Four megapixels, written on the outside so that people know. | It has a sepia mode. Nobody has ever been able to explain why. |
| **Twin lens** | You look down into the top, and left is right. | You will chase your subject out of the picture, in the wrong direction, with confidence. |
| **Rangefinder** | Sharp and serious. Slide film comes back in little mounts. | Within a week you'll be saying "glass" when you mean "lens". |
| **Single use** | Plastic lens, soft corners, a little light leaking in. Dressed in cardboard. | Develop before 12/95. You're late. |

Every one has its own sounds, its own finder and its own opinion about what colour things are.

## One tree, four films

| Slide 64 | Slide 50 | Portrait 400 | Cinema 500 |
| --- | --- | --- | --- |
| ![A Christmas tree on Slide 64: deep, calm and rather serious](docs/readme/slide64.jpg) | ![The same tree on Slide 50: the greens have had a coffee](docs/readme/slide50.jpg) | ![The same tree on Portrait 400: warm, as if the tree had just been told it looks lovely](docs/readme/portrait400.jpg) | ![The same tree on Cinema 500: every light glows, and somebody in this room is about to get bad news by phone](docs/readme/cinema500.jpg) |

Changed your mind? Open a photo, tap **Change film**, and the same shot is developed again on another one. In 1994 this
needed a time machine and an apology.

## How to hold it

- Tap the finder to put the camera to your eye. Tap again to come back to the present.
- Press the big white button, the actual shutter on the camera, or the space bar. They all go click.
- Drag to look around. You can photograph a Christmas room, Venice, a night square, a London street, an autumn park and
  a painter's room, all without packing.
- **My camera** swaps those for wherever you really are. It asks first, and only when you press it.
- **Cameras** takes you to the shelf. Swipe, choose, **Take it**.
- **Photos** is a wooden table with everything you've taken, including the ones of the floor.

![A dark wooden table with six photos on it: an instant tree, a sunset, a black and white window, a street with the date burned into the corner, a square at night and a very bright garden. Nobody was asked to smile.](docs/readme/table.jpg)

## House rules

- Your photos stay in your own browser. No account, no upload, nobody to send them to by accident. Clear the browser's
  data and they're gone, like the box your parents definitely still have somewhere.
- Film runs out. The camera then rewinds it, loudly, and puts in a new roll. This is the only shop where film is free.
- Every camera is a POMELO. POMELO doesn't exist, which has done wonders for its prices.
- The sound button is at the top right. The cameras don't know you're in a meeting.

## Run it

```sh
npm ci
npm run dev       # http://localhost:5930
npm run check     # types, and that every camera, film, place and sound is really there
npm run build
npm run preview   # http://localhost:5931
```

Pushing `main` publishes the site to GitHub Pages.

How a photo is made, and how to add a film, a place or a camera: [development notes](docs/DEVELOPMENT.md). Also
[the design](docs/DESIGN.md) · [the 3D brief](docs/3D.md) · [sound sources](public/audio/SOURCES.md) ·
[licences](public/licenses.txt)

*No film was harmed in the making of this website. If your photo came out badly, congratulations: it works.*
