import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
await page.goto('http://localhost:5212', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, difficulty: 'easy', seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1700);
const cam = (side) => page.evaluate((sd) => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('fc' + (window._cs = (window._cs || 0) + 1), () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    const fx = dx/l, fz = dz/l, rx = -fz, rz = fx;
    T.cameras[0].position.set(sd ? me[0]+rx*3.6 : me[0]+fx*3.8, me[1] + 1.0, sd ? me[2]+rz*3.6 : me[2]+fz*3.8);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
}, side);
await cam(false);
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(650);
await page.screenshot({ path: 'reports/weapon-in-hand/f-pan-guard-front.png' });
await cam(true); await page.waitForTimeout(250);
await page.screenshot({ path: 'reports/weapon-in-hand/f-pan-guard-side.png' });
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await browser.close();
console.log('done');
