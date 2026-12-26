#!/usr/bin/env node
// Opens the page in a silent, invisible Chrome on the GPU, plays it, takes pictures.
//   node Tools/play.mjs [--size phone|phone-l|laptop|wide|WxH] [--dpr n] [--url u] [--cam video.mjpeg] '<js: page, shot(name), wait(ms), tap(id)>'
import { chromium } from 'playwright-core';
import { mkdirSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
const a = process.argv.slice(2), opt = (n, d) => { const i = a.indexOf('--' + n); return i < 0 ? d : a.splice(i, 2)[1]; };
const SIZES = { phone: [402, 712], 'phone-l': [874, 340], laptop: [1512, 826], short: [1280, 640], wide: [1920, 1080], narrow: [1024, 768], 'duo-out': [382, 580], 'duo-out-l': [594, 368], 'duo-in': [669, 866], 'duo-in-l': [951, 584] };
const size = opt('size', 'phone'), [w, h] = SIZES[size] ?? size.split('x').map(Number), touch = /phone|duo/.test(size), dpr = +opt('dpr', touch ? 2 : 1), url = opt('url', 'http://localhost:5930/'), cam = opt('cam', ''), body = a[0] ?? "await shot('page')";
mkdirSync('.qa/shots', { recursive: true });
const store = homedir() + '/Library/Caches/ms-playwright/', shell = readdirSync(store).filter(d => d.startsWith('chromium_headless_shell-')).sort().at(-1);
const b = await chromium.launch({ executablePath: `${store}${shell}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', ...(cam ? ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', `--use-file-for-fake-video-capture=${cam}`] : [])] });
try {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, screen: { width: w, height: h }, deviceScaleFactor: dpr, hasTouch: touch, isMobile: touch, acceptDownloads: true, permissions: cam ? ['camera'] : [] }), page = await ctx.newPage();
  const told = new Set(); page.on('console', m => { const t = m.text().slice(0, 900); if (['error', 'warning'].includes(m.type()) && !told.has(t)) { told.add(t); console.log('page', m.type(), t); } }); page.on('pageerror', e => console.log('page error', e.stack?.slice(0, 700))); page.on('response', r => { if (r.status() >= 400) console.log(r.status(), r.url()); });
  await page.goto(url); const wait = ms => page.waitForTimeout(ms), ready = () => page.waitForFunction(() => !document.getElementById('load').classList.contains('on') && document.getElementById('placename').textContent, null, { timeout: 30000 });
  await ready(); await wait(900);
  const shot = (n, o = {}) => page.screenshot({ path: `.qa/shots/${n}.png`, ...o }), tap = id => page.click('#' + id, { force: true, timeout: 5000 });
  await new (Object.getPrototypeOf(async () => {}).constructor)('page', 'shot', 'wait', 'tap', 'ctx', body)(page, shot, wait, tap, ctx);
} finally { await b.close(); }
