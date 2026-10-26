// Diag 2 : même pose close-34, variantes b/c/d appliquées en direct sur le modèle affiché.
import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('pageerror', (e) => console.log('pageerror:', e.message));
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => { window.__glbEuler = [-0.7, 0.5, 0]; window.gameHooks.pickWeapon(0); });
await page.waitForTimeout(1800);
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('trialcam', () => {
    const arme = T.scene.getObjectByName('arme-preset-frying-pan-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + 1.3, q.y + 0.5, q.z + 1.3);
    T.cameras[0].lookAt(q);
  }, 900);
});
await page.waitForTimeout(400);

const info = () => page.evaluate(() => {
  const arme = window.ctx.three.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  const out = [];
  arme.traverse((o) => { if (o.isMesh) out.push({ n: o.name, t: o.material?.type, map: !!o.material?.map, vis: o.visible }); });
  return out;
});

// État livré = variante 'c' (toon+map+outline)
console.log('c:', JSON.stringify(await info()));
await page.screenshot({ path: 'reports/pipeline-3d-essai/v2/diag2-c.png' });

// 'b' : cacher les coques __outline
await page.evaluate(() => {
  const arme = window.ctx.three.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  arme.traverse((o) => { if (o.name.endsWith('__outline')) o.visible = false; });
});
await page.waitForTimeout(150);
console.log('b:', JSON.stringify(await info()));
await page.screenshot({ path: 'reports/pipeline-3d-essai/v2/diag2-b.png' });

// 'd' : MeshBasicMaterial + même map
await page.evaluate(async () => {
  const THREE = await import('/node_modules/three/build/three.module.js');
  const arme = window.ctx.three.scene.getObjectByName('arme-preset-frying-pan-p0-0');
  arme.traverse((o) => {
    if (o.isMesh && !o.name.endsWith('__outline')) o.material = new THREE.MeshBasicMaterial({ map: o.material.map });
  });
});
await page.waitForTimeout(150);
console.log('d:', JSON.stringify(await info()));
await page.screenshot({ path: 'reports/pipeline-3d-essai/v2/diag2-d.png' });
await browser.close();
