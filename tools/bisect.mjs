// Bissect : variante 'd' (MeshBasicMaterial + map brute) sur raw glb puis chaque variante optimisée.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('pageerror', (e) => console.log('pageerror:', e.message));
const url = 'http://localhost:5201';
try { if (!(await fetch(url)).ok) throw 0; } catch { }
await page.goto(url, { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => {
  window.__panVariant = 'd';
  window.__panSrc = '/assets/pipeline-3d/frying-pan-raw.glb';
  window.gameHooks.pickWeapon(0);
  const ctx = window.ctx, T = ctx.three;
  let off = [1.3, 0.5, 1.3];
  ctx.loop.addSystem('trialcam', () => {
    const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
});
const OUT = 'reports/pipeline-3d-essai/v2';
await page.waitForTimeout(2000);
await page.screenshot({ path: `${OUT}/bisect-raw.png` });
await page.evaluate(() => {
  window.__panSrc = '/assets/pipeline-3d/frying-pan-v2-512.glb';
  window.gameHooks.pickWeapon(1);
});
await page.waitForTimeout(100);
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1500);
await page.screenshot({ path: `${OUT}/bisect-opt.png` });
console.log('done');
await browser.close();
