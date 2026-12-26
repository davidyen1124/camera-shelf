# Camera Shelf: QA checklist

Desktop: `node Tools/play.mjs` (silent, GPU). Phone: Safari on this site's iPhone simulator.

## First ten seconds
- [ ] Fresh load → a camera's back fills the screen within 3 s, its finder shows the place live, a ring marks the finder
- [ ] No camera permission is asked before "My camera" is pressed

## Every camera (six)
- [ ] In hand → fills the free part of the screen, nothing under the bars, looks like a real object
- [ ] Tap the finder → the eye moves in, the picture fills the screen, frame lines sit right; tap → back in hand
- [ ] iPhone, silent mode on: the shutter is heard (`navigator.audioSession.type` is `playback`; with the sound button off it is `ambient`)
- [ ] Shutter (button, the 3D shutter, Space) → button goes down, sound, finder blinks, the photo lands in Photos
- [ ] Upright and level (Turn) → the photo has the same way up as the preview
- [ ] Each film → its own look; the list shows the current view on each film
- [ ] Instant: comes out upside down, turns, develops in about 12 s, tap puts it away
- [ ] Digital: review on its own screen, counter goes down, four colour modes
- [ ] Pocket 35: date on the photo, switch turns it off

## Shelf
- [ ] Cameras → the camera turns round and goes to its place; swipe, dots, arrows; tap or "Take it" → it comes to the hands
- [ ] Reload → the last camera, place and film are still there

## Places and own camera
- [ ] Six places → drag looks around, sharp after a moment, exposure settles
- [ ] My camera → allow: live preview, selfie mirrored, photo not mirrored; deny: one plain sentence, the place stays
- [ ] iPhone Duo: My camera stays upright folded, open, turned, folded while it runs, and after switching tabs (Safari forgets a quarter turn on the open screen; `lying` in src/world.ts puts it back)

## Photos
- [ ] Table with every photo; open, save (file has the border), change film, delete (asks once more), empty state

## Sizes
- [ ] phone, phone-l, duo-out, duo-out-l, duo-in, duo-in-l, laptop, short, wide, narrow: nothing cut off or overlapping
- [ ] The same with every list, the shelf and one photo open (`page.addScriptTag({ path: 'Tools/layout.js' })`, then `__layout()` names what is cut off or covered). In real Safari the open Duo on its side shows only 951 x 537, less than the browser test
- [ ] Turning the phone in every view keeps the view

## Must never happen
- [ ] A photo that differs from what the frame lines showed
- [ ] Sound before the first tap, or after leaving the page

## Needs a real phone
- The real camera, the sound on speakers, the frame rate, heat
