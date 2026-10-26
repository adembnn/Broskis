// Captures pan-v2, pass 2 : prouve que le glb est à l'écran, caméras contrôlées (fiches #23 v2 + #30).
// Usage : node tools/capture-pan-v2.mjs [--url http://localhost:5201]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const url = opt('--url', 'http://localhost:5201');
const OUT = 'reports/pipeline-3d-essai/v2';
mkdirSync(OUT, { recursive: true });

async function up(u) { try { return (await fetch(u)).ok; } catch { return false; } }
let server;
if (!(await up(url))) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', '5201', '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 40 && !(await up(url)); i++) await new Promise((r) => setTimeout(r, 500));
}

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
const logs = [];
let glbLoaded = false;
page.on('console', (m) => {
  const t = m.text();
  if (t.includes('[trial pan-v2]')) glbLoaded = true;
  if (m.type() === 'error' || t.includes('trial')) logs.push(`${m.type()}: ${t}`);
});
page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));

await page.goto(url, { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  // vsAI: false -> P2 est un humain sans entrées : il reste planté, pas de tirs ni d'anneau de parade.
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForFunction(() => window.__glbDone || document.title, null, { timeout: 100 }).catch(() => {});
for (let i = 0; i < 100 && !glbLoaded; i++) await page.waitForTimeout(100);
console.log('glbLoaded flag:', glbLoaded);

// Diagnostic + caméra de debug (ordre 900 : après le rig, avant le rendu à 1000).
const diag = await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  if (!arme) return { erreur: 'arme introuvable' };
  const meshes = [];
  arme.traverse((o) => { if (o.isMesh) meshes.push({ nom: o.name, type: o.material?.type, map: !!o.material?.map, visible: o.visible }); });
  const p = arme.getWorldPosition(new T.cameras[0].position.constructor());
  const s = arme.getWorldScale(new T.cameras[0].position.constructor());
  let off = null;
  ctx.loop.addSystem('trialcam', () => {
    if (!off) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
  window.__camOff = (v) => { off = v; };
  window.__armePos = () => arme.getWorldPosition(new T.cameras[0].position.constructor()).toArray();
  return { rootVisible: arme.visible, pos: p.toArray().map((v) => +v.toFixed(2)), scale: s.toArray().map((v) => +v.toFixed(3)), meshes };
});
console.log('DIAG', JSON.stringify(diag));

const shot = async (n) => page.screenshot({ path: `${OUT}/${n}.png` });
const cam = (v) => page.evaluate((x) => window.__camOff(x), v);

await page.waitForTimeout(400);
await cam([1.3, 0.45, 1.3]); await page.waitForTimeout(350);
await shot('pan-v2-close-34');
await cam([0, 0.35, 1.9]); await page.waitForTimeout(350);
await shot('pan-v2-close-side');
await cam([-1.6, 0.35, 0.9]); await page.waitForTimeout(350);
await shot('pan-v2-close-left');
await cam(null); await page.waitForTimeout(400);
await shot('pan-v2-idle-gamecam');
await cam([1.3, 0.45, 1.3]);
await page.evaluate(() => window.gameHooks.input(0, 'right', true));
await page.waitForTimeout(400); await shot('pan-v2-run');
await page.evaluate(() => window.gameHooks.input(0, 'right', false));
await page.waitForTimeout(250);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(600); await shot('pan-v2-charge');
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(300); await shot('pan-v2-throw');
await page.waitForTimeout(1200);
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(350); await shot('pan-v2-guard');
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));

console.log(logs.join('\n') || 'aucune erreur console');
await browser.close();
server?.kill();
