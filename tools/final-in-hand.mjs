// Captures finales #31 : poêle en main (idle/run/garde/bash) + stapler glb (idle/tir) ; le mur n'apparaît plus.
import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('pageerror', (e) => console.log('pageerror:', e.message));
await page.goto('http://localhost:5212', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1800);
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  let off = null, name = 'arme-preset-frying-pan-p0-0';
  ctx.loop.addSystem('trialcam', () => {
    if (!off) return;
    const arme = T.scene.getObjectByName(name);
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
  window.__camOff = (v) => { off = v; };
  window.__camObj = (n) => { name = n; };
});
const OUT = 'reports/weapon-in-hand';
const shot = (n) => page.screenshot({ path: `${OUT}/${n}.png` });
const cam = (v) => page.evaluate((x) => window.__camOff(x), v);

await cam([1.4, 0.6, 1.4]); await page.waitForTimeout(300);
await shot('pan-idle-34');
await cam(null); await page.waitForTimeout(300); await shot('pan-idle-gamecam');
await cam([1.4, 0.6, 1.4]);
await page.evaluate(() => window.gameHooks.input(0, 'right', true));
await page.waitForTimeout(500); await shot('pan-run');
await page.evaluate(() => window.gameHooks.input(0, 'right', false));
await page.waitForTimeout(300);
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(500); await shot('pan-guard-34');
await cam(null); await page.waitForTimeout(150); await shot('pan-guard-gamecam');
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await page.waitForTimeout(400);
await cam([1.6, 0.7, 1.6]);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(500);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(450); await shot('pan-fire-34');   // mi-bash, poêle en main, pas de mur
await cam(null); await page.waitForTimeout(100); await shot('pan-fire-gamecam');
await page.waitForTimeout(1200);
await page.evaluate(() => { window.gameHooks.pickWeapon(1); window.__camObj('arme-preset-stapler-p0-1'); });
await page.waitForTimeout(1600);
await cam([1.4, 0.6, 1.4]); await page.waitForTimeout(300);
await shot('stapler-idle-34');
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(400); await shot('stapler-fire-34');
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
console.log('done');
await browser.close();
