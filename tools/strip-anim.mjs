import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 800 } });
await page.goto('http://localhost:5214', { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, difficulty: 'easy', seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('fc', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    T.cameras[0].position.set(me[0] + dx/l*3.2 - dz/l*1.2, me[1] + 0.9, me[2] + dz/l*3.2 + dx/l*1.2);
    T.cameras[0].lookAt(me[0], me[1] + 0.8, me[2]);
  }, 900);
});
async function strip(name, ms) {
  for (let i = 0; i < 4; i++) {
    await page.screenshot({ path: `reports/weapon-anim/${name}-${i}.png` });
    await page.waitForTimeout(ms);
  }
}
// stapler fire : clip `fire` (machoire) + recul
await page.evaluate(() => window.gameHooks.pickWeapon(1));
await page.waitForTimeout(1600);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(380);
await strip('stapler-fire', 120);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(900);
// pan bash : squash au feu
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(1400);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(420);
await strip('pan-bash', 110);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(900);
// duck : lancer → impact squash (le canard part, on regarde la main puis le sol)
await page.evaluate(() => window.gameHooks.pickWeapon(2));
await page.waitForTimeout(1400);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(700);
await strip('duck-impact', 180);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
// sticker : lancer une arme sticker n'existe pas → on force via pickWeapon? Les 3 sont glb.
// Sticker test : retirer model3d au runtime pour voir le spring sur sticker.
await page.evaluate(async () => { window.ctx.state.players[0].weapons[1] = { ...window.ctx.state.players[0].weapons[1], model3d: undefined }; });
await page.evaluate(() => window.gameHooks.pickWeapon(1));
await page.waitForTimeout(1400);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(380);
await strip('sticker-fire', 110);
await browser.close();
console.log('done');
