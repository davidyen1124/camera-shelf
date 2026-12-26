import type { Lens } from './film';

export type Finder = 'eye' | 'glass' | 'lcd';
export type Cam = {
  id: string; name: string; size: [number, number, number];   // metres
  frame: [number, number]; focal: number;                     // mm
  out: [number, number]; films: string[]; lens: Lens; grain: number; halo: number;
  finder: Finder; fm: number; field: number;                  // how much of the finder the film gets; apparent width in degrees
  tilt: number; lit: number; turns: boolean;           // lit: a black camera needs more light to be seen
  flash: boolean; date: boolean; back: 'print' | 'slide' | 'instant' | 'file' | 'square';
  wait: number;                                               // ms between shots
};
/** Kinds of camera everybody's parents had; the designs and numbers are ours. */
export const CAMS: Cam[] = [
  { id: 'compact', name: 'Pocket 35', size: [.123, .067, .043], frame: [36, 24], focal: 35, out: [1800, 1200], films: ['warm200', 'everyday400', 'green400', 'night800'],
    lens: { bend: .012, fringe: .0011, soft: .012, edge: .05, dark: 1.0, glow: .05, leak: 0 }, grain: 1.7, halo: 1, finder: 'eye', fm: .86, field: 36, tilt: .2, lit: .44, turns: true, flash: true, date: true, back: 'print', wait: 900 },
  { id: 'instant', name: 'Instant', size: [.118, .122, .062], frame: [46, 62], focal: 60, out: [920, 1240], films: ['instant', 'peel100'],
    lens: { bend: .02, fringe: .0016, soft: .075, edge: .16, dark: .9, glow: .10, leak: 0 }, grain: 1.2, halo: .4, finder: 'eye', fm: .84, field: 30, tilt: .24, lit: .31, turns: false, flash: true, date: false, back: 'instant', wait: 4200 },
  { id: 'digital', name: 'Digital 2003', size: [.105, .062, .034], frame: [7.2, 5.4], focal: 7.7, out: [1600, 1200], films: ['chip', 'chipvivid', 'chipmono', 'chipsepia'],
    lens: { bend: .022, fringe: .0012, soft: .0022, edge: .006, dark: .55, glow: .07, leak: 0 }, grain: 1, halo: 0, finder: 'lcd', fm: 1, field: 0, tilt: .16, lit: .31, turns: true, flash: true, date: false, back: 'file', wait: 1700 },
  { id: 'twin', name: 'Twin lens', size: [.075, .15, .1], frame: [56, 56], focal: 80, out: [1600, 1600], films: ['mono400', 'portrait400', 'vivid100'],
    lens: { bend: .004, fringe: .0005, soft: .016, edge: .07, dark: .75, glow: .06, leak: 0 }, grain: 1.5, halo: .8, finder: 'glass', fm: 1, field: 0, tilt: 1.12, lit: .44, turns: false, flash: true, date: false, back: 'square', wait: 900 },
  { id: 'rangefinder', name: 'Rangefinder', size: [.138, .077, .065], frame: [36, 24], focal: 50, out: [1800, 1200], films: ['slide64', 'slide100', 'slide50', 'portrait400', 'cinema500'],
    lens: { bend: .003, fringe: .0004, soft: .009, edge: .03, dark: .8, glow: .035, leak: 0 }, grain: 1.4, halo: 1.2, finder: 'eye', fm: .74, field: 44, tilt: .2, lit: .44, turns: true, flash: true, date: false, back: 'slide', wait: 900 },
  { id: 'oneuse', name: 'Single use', size: [.11, .058, .032], frame: [36, 24], focal: 32, out: [1800, 1200], films: ['everyday400', 'green400'],
    lens: { bend: .045, fringe: .0042, soft: .034, edge: .20, dark: 1.7, glow: .13, leak: .16 }, grain: 1.9, halo: 1.1, finder: 'eye', fm: .8, field: 32, tilt: .2, lit: .31, turns: true, flash: true, date: false, back: 'print', wait: 1000 },
];
export const FILMS: Record<string, { name: string; note: string; slide?: boolean; mono?: boolean; halo?: number }> = {
  warm200: { name: 'Warm 200', note: 'Golden colour' }, everyday400: { name: 'Everyday 400', note: 'Bright colour' }, green400: { name: 'Green 400', note: 'Cool greens' },
  portrait400: { name: 'Portrait 400', note: 'Soft skin colours' }, vivid100: { name: 'Vivid 100', note: 'Strong colour, fine grain' }, night800: { name: 'Night 800', note: 'For low light' },
  cinema500: { name: 'Cinema 500', note: 'Movie film, red halos', halo: 4.5 }, mono400: { name: 'Mono 400', note: 'Black and white', mono: true },
  slide64: { name: 'Slide 64', note: '1970s magazine colour', slide: true }, slide100: { name: 'Slide 100', note: 'Clean slide', slide: true }, slide50: { name: 'Slide 50', note: 'Deep greens and blues', slide: true },
  instant: { name: 'Instant', note: 'Pale, milky blacks' }, peel100: { name: 'Peel-apart 100', note: 'Older instant film' }, chip: { name: 'Normal', note: 'Colour mode' }, chipvivid: { name: 'Vivid', note: 'Loud colour' }, chipmono: { name: 'Black & white', note: 'Without colour' }, chipsepia: { name: 'Sepia', note: 'Brown, the way menus had it' },
};
/** no film inside: the digital camera and its colour modes */
export const isChip = (f: string) => f.startsWith('chip'), MODES = ['chip', 'chipvivid', 'chipmono', 'chipsepia'];
