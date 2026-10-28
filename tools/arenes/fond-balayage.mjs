// Fond 360 (#13) : balayage de réglages `chroma:intensite` dans UNE session (on change l'URL puis on relance le match : le moteur relit les paramètres).
// Pour chaque réglage, 2 caps (0 et 180) de l'ensemble _sans-hud / _nofond (fond de scène magenta) / _nohero, monde gelé, adversaire immobile ; puis python fond_mesures.py (caps présents seulement).
// Usage : node tools/arenes/fond-balayage.mjs --fond c1 --extra "&horizon=0.9787&rep=4&pied=-7" --reglages 0.45:0.5,0.35:0.4 --out <dossier> [--caps 0,180] [--port 5200]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const FOND = opt('--fond', null); if (!FOND) { console.error('--fond cN requis'); process.exit(2); }
const OUT = opt('--out', null); if (!OUT) { console.error('--out requis'); process.exit(2); }
const PORT = +opt('--port', '5200');
const CAPS = opt('--caps', '0,180').split(',').map(Number);
const REGLAGES = opt('--reglages', '0.45:0.5').split(',').map((s) => s.split(':').map(Number));
// --variantes "rep=3&pied=-12&chroma=1&intensite=1;rep=2&pied=-7&chroma=1&intensite=1" : une liste de morceaux d'URL (séparés par ;), chacun appliqué tel quel (remplace --reglages)
const VARIANTES = opt('--variantes', null)?.split(';');
const URL = `http://localhost:${PORT}/?map=pool&demo=1&q=high&fond=${FOND}${opt('--extra', '')}`;
const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) { server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' }); for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500)); }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const context = await browser.newContext({ viewport: { width: 832, height: 384 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
const page = await context.newPage();
await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
let first = true;
for (const [vi, reglage] of (VARIANTES ?? REGLAGES).entries()) {
  const dir = join(OUT, VARIANTES ? `v${vi}` : `b${reglage[0]}_${reglage[1]}`); mkdirSync(dir, { recursive: true });
  if (VARIANTES) writeFileSync(join(dir, 'reglage.txt'), reglage);
  const qs = VARIANTES ? Object.fromEntries(new URLSearchParams(reglage)) : { chroma: reglage[0], intensite: reglage[1] };
  const ancien = await page.evaluate(() => window.ctx.three.scene.getObjectByName('lsky-panorama')?.uuid ?? null);
  await page.evaluate(([q, premier]) => {
    clearInterval(window.__figer); window.ctx.loop.timeScale = 1; window.ctx.three.uiRoot.style.visibility = 'hidden';
    const u = new URL(location.href); for (const [k, v] of Object.entries(q)) u.searchParams.set(k, v); history.replaceState(null, '', u);
    window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' });
  }, [qs, first]);
  first = false;
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction((old) => { const o = window.ctx.three.scene.getObjectByName('lsky-panorama'); return !!o && o.uuid !== old; }, ancien, { timeout: 150000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 150000 });
  await sleep(1500);
  for (const cap of CAPS) {
    await page.evaluate((deg) => {
      const a = (deg * Math.PI) / 180, s = window.ctx.state; const hero = [0, -0.97, 0], opp = [7 * Math.cos(a), -0.9, 7 * Math.sin(a)];
      clearInterval(window.__figer); window.ctx.loop.timeScale = 1; const poser = () => { s.players[0].pos = [...hero]; s.players[1].pos = [...opp]; }; poser(); window.__figer = setInterval(poser, 30);
    }, cap);
    await sleep(3200);
    await page.evaluate(() => { window.ctx.loop.timeScale = 0; }); await sleep(400);
    const base = join(dir, `fond-${FOND}_832x384_cap${cap}`);
    await page.screenshot({ path: `${base}_sans-hud.png` });
    await page.evaluate(() => { const sc = window.ctx.three.scene; const o = sc.getObjectByName('lsky-panorama'); if (o) o.visible = false; window.__bg = sc.background; sc.background = new sc.fog.color.constructor(1, 0, 1); window.ctx.three.renderer.setClearColor(0xff00ff); });
    await sleep(250); await page.screenshot({ path: `${base}_nofond.png` });
    await page.evaluate(() => { const sc = window.ctx.three.scene; const o = sc.getObjectByName('lsky-panorama'); if (o) o.visible = true; sc.background = window.__bg; });
    await page.evaluate(() => {
      const sc = window.ctx.three.scene, p0 = window.ctx.state.players[0].pos; let hero = null, best = 1e9; const v = new window.ctx.three.camera.position.constructor();
      sc.traverse((o) => { if (o.name.startsWith('fighter-') && !o.name.includes('/')) { o.getWorldPosition(v); const d = Math.hypot(v.x - p0[0], v.z - p0[2]); if (d < best) { best = d; hero = o; } } });
      if (hero) {
        // boîte écran du héros (pixels) : les mesures ne regardent que ce rectangle pour le masque du héros (le reste de l'image peut bouger : accessoires qui se posent)
        const cam = window.ctx.three.views()[0].camera, W = window.innerWidth, H = window.innerHeight, V = cam.position.constructor; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
        hero.updateWorldMatrix(true, true);
        hero.traverse((o) => { if (o.isMesh && o.geometry) { o.geometry.computeBoundingBox(); const bb = o.geometry.boundingBox;
          for (const x of [bb.min.x, bb.max.x]) for (const y of [bb.min.y, bb.max.y]) for (const z of [bb.min.z, bb.max.z]) { const q = new V(x, y, z).applyMatrix4(o.matrixWorld).project(cam); const px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); y0 = Math.min(y0, py); x1 = Math.max(x1, px); y1 = Math.max(y1, py); } } });
        window.__heroBox = [Math.round(x0) - 12, Math.round(y0) - 12, Math.round(x1) + 12, Math.round(y1) + 12];
        hero.visible = false; window.__heroHide = hero;
      }
    });
    await page.screenshot({ path: `${base}_nohero.png` });
    writeFileSync(`${base}_herobox.json`, JSON.stringify(await page.evaluate(() => window.__heroBox ?? null)));
    await page.evaluate(() => { if (window.__heroHide) window.__heroHide.visible = true; window.ctx.loop.timeScale = 1; });
  }
}
await browser.close(); server?.kill();
console.log('balayage fini', OUT);
