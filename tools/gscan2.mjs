// Scan slotPoseGuard.shield pendant la garde, caméra frontale.
import { chromium } from 'playwright';
const EULERS = JSON.parse(process.argv[2]);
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
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('frontcam', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    T.cameras[0].position.set(me[0] + dx/l*3.8, me[1] + 1.0, me[2] + dz/l*3.8);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
});
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(600);
let i = 0;
for (const e of EULERS) {
  await page.evaluate(async (arr) => { const { WEAPON_FX } = await import('/src/scene/weapons/tokens.ts'); const r = WEAPON_FX.slotPoseGuard.shield.rot; r[0]=arr[0]; r[1]=arr[1]; r[2]=arr[2]; const pp = WEAPON_FX.slotPoseGuard.shield.pos; pp[0]=arr[3]||0; pp[1]=arr[4]||0; pp[2]=arr[5]||0; }, e);
  await page.waitForTimeout(200);
  await page.screenshot({ path: `reports/weapon-in-hand/gs-${i}.png` });
  console.log(i, JSON.stringify(e)); i++;
}
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await browser.close();
