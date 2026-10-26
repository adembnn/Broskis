// Référence KayKit : 1H_Sword (main droite) + Round_Shield (main gauche) visibles, poses clés.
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
await page.waitForTimeout(800);
await page.evaluate(() => {
  const T = window.ctx.three;
  let slotR, slotL;
  T.scene.traverse(o => { if (o.name === 'handslotr' && !slotR) slotR = o; if (o.name === 'handslotl' && !slotL) slotL = o; });
  for (const s of [slotR, slotL]) for (const c of s.children) c.visible = /1H_Sword$|Round_Shield/.test(c.name);
  ctx.loop.addSystem('refcam', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    const fx = dx/l, fz = dz/l, rx = -fz, rz = fx;
    T.cameras[0].position.set(me[0] + fx*3.2 + rx*2.0, me[1] + 1.1, me[2] + fz*3.2 + rz*2.0);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
});
await page.waitForTimeout(600);
const OUT = 'reports/weapon-in-hand';
await page.screenshot({ path: `${OUT}/ref-idle.png` });
await page.evaluate(() => window.gameHooks.input(0, 'up', true));
await page.waitForTimeout(500);
await page.screenshot({ path: `${OUT}/ref-run.png` });
await page.evaluate(() => window.gameHooks.input(0, 'up', false));
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(550);
await page.screenshot({ path: `${OUT}/ref-guard.png` });
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));
await page.waitForTimeout(400);
// bash : clip guardCounter via fire du shield (pick weapon 1)
await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(300);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(450);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(300);
await page.screenshot({ path: `${OUT}/ref-bash.png` });
await page.waitForTimeout(900);
// shoot1h : pick stapler
await page.evaluate(() => window.gameHooks.pickWeapon(1));
await page.waitForTimeout(500);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(420);
await page.screenshot({ path: `${OUT}/ref-shoot.png` });
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(800);
// throwP : pick duck
await page.evaluate(() => window.gameHooks.pickWeapon(2));
await page.waitForTimeout(500);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(400);
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(200);
await page.screenshot({ path: `${OUT}/ref-throw.png` });
console.log('done');
await browser.close();
