import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
await page.goto('http://localhost:5212', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-stapler', 'preset-frying-pan', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: false, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1600);
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  let off = null;
  ctx.loop.addSystem('trialcam', () => {
    if (!off) return;
    const arme = T.scene.getObjectByName('arme-preset-stapler-p0-0');
    if (!arme) return;
    const q = arme.getWorldPosition(new T.cameras[0].position.constructor());
    T.cameras[0].position.set(q.x + off[0], q.y + off[1], q.z + off[2]);
    T.cameras[0].lookAt(q);
  }, 900);
  window.__camOff = (v) => { off = v; };
});
await page.evaluate(() => window.__camOff([1.2, 0.5, 1.2]));
const eulers = [[0,0,0],[0,0,1.57],[0,0,-1.57],[0,1.57,0],[0,-1.57,0],[1.57,0,0],[-1.57,0,0],[0,0,3.14]];
let i = 0;
for (const e of eulers) {
  await page.evaluate(async (arr) => { const { WEAPON_FX } = await import('/src/scene/weapons/tokens.ts'); const t = WEAPON_FX.glbHold.blaster; t[0]=arr[0]; t[1]=arr[1]; t[2]=arr[2]; }, e);
  await page.waitForTimeout(250);
  await page.screenshot({ path: `reports/weapon-in-hand/bl-euler-${i}.png` });
  console.log(i, JSON.stringify(e));
  i++;
}
await browser.close();
