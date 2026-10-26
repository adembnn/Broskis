import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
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
  ctx.loop.addSystem('showcase', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    const fx = dx/l, fz = dz/l, rx = fz, rz = -fx; // avant-gauche (main gauche visible)
    T.cameras[0].position.set(me[0] + fx*3.6 + rx*1.1, me[1] + 1.0, me[2] + fz*3.6 + rz*1.1);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
});
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(600);
const eulers = [[-0.7,0.5,0],[0,0,0],[1.57,0,0],[-1.57,0,0],[0,1.57,0],[0,-1.57,0],[0,0,1.57],[0,0,-1.57],[-1.2,-0.5,0]];
let i = 0;
for (const e of eulers) {
  await page.evaluate(async (arr) => { const { WEAPON_FX } = await import('/src/scene/weapons/tokens.ts'); const t = WEAPON_FX.glbHoldGuard.shield; t[0]=arr[0]; t[1]=arr[1]; t[2]=arr[2]; }, e);
  await page.waitForTimeout(200);
  await page.screenshot({ path: `reports/weapon-in-hand/g2-e${i}.png` });
  console.log(i, JSON.stringify(e)); i++;
}
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await browser.close();
