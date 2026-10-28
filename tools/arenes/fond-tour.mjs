// Fond 360 de la piscine (#13) : « tour d'horizon » du panorama tel que le MOTEUR le dessine. La caméra est posée au centre de l'arène (0 ; 3,6 ; 0), tourne de 4,93° en 4,93°
// (73 images de 40 px, tangage +8°), seul le panorama est visible ; on garde la colonne centrale de chaque image (±2,5°) et on les met bout à bout (python tools/arenes/fond_tour.py).
// Une couture du cylindre, un raccord de l'image ou une compensation de vignette ratée se voit comme une marche dans la bande ainsi dépliée.
// Usage : node tools/arenes/fond-tour.mjs --fond c4 [--out <dossier des colonnes>] [--port 5195] [--extra "&rep=4"]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const FOND = opt('--fond', null); if (!FOND) { console.error('--fond cN requis'); process.exit(2); }
const OUT = opt('--out', join(ROOT, 'reports/arenes-v1/fond360/jeu', FOND, 'tour-colonnes'));
const PORT = +opt('--port', '5195');
mkdirSync(OUT, { recursive: true });
const URL = `http://localhost:${PORT}/?map=pool&demo=1&q=high&fond=${FOND}${opt('--extra', '')}`;
const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) { server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' }); for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500)); }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const W = 832, H = 384;
const context = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
const page = await context.newPage();
await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => !!window.ctx.three.scene.getObjectByName('lsky-panorama'), null, { timeout: 60000 });
await sleep(1500);
await page.evaluate(() => {
  const c = window.ctx; c.three.uiRoot.style.visibility = 'hidden'; c.loop.timeScale = 0;
  const sc = c.three.scene, pano = sc.getObjectByName('lsky-panorama');
  for (const o of sc.children) if (o !== pano) o.visible = false;
  window.__yaw = 0;
  const r0 = c.three.render;
  c.three.render = () => { for (const v of c.three.views()) { const k = v.camera; k.position.set(0, 3.6, 0); k.rotation.order = 'YXZ'; k.rotation.set((8 * Math.PI) / 180, window.__yaw, 0); k.updateMatrixWorld(true); } r0(); };
});
const N = 73, colW = 40; // au centre de l'image, 1° = 8,09 px (FOV vertical 45°, 384 px de haut) : 40 px = 4,93° = 360°/73, colonnes jointives sans étirement
for (let i = 0; i < N; i++) {
  await page.evaluate((a) => { window.__yaw = (-a * Math.PI) / 180; }, (i * 360) / N);
  await sleep(120);
  await page.screenshot({ path: join(OUT, `${String(i).padStart(2, '0')}.png`), clip: { x: (W - colW) / 2, y: 0, width: colW, height: H } });
}
await browser.close(); server?.kill();
console.log('colonnes dans', OUT);
