// Showcase #31 v2 : caméra fixe devant P1, poses par arme.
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
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, difficulty: 'easy', seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.addSystem('showcase', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    const fx = dx/l, fz = dz/l, rx = -fz, rz = fx;
    T.cameras[0].position.set(me[0] + fx*3.8 + rx*0.8, me[1] + 1.0, me[2] + fz*3.8 + rz*0.8);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
});
await page.waitForTimeout(400);
const OUT = 'reports/weapon-in-hand';
const shot = (n) => page.screenshot({ path: `${OUT}/${n}.png` });
const inp = (a, d) => page.evaluate(([x, y]) => window.gameHooks.input(0, x, y), [a, d]);
const pick = (i) => page.evaluate((x) => window.gameHooks.pickWeapon(x), i);

await pick(0); await page.waitForTimeout(1800);
await shot('s-pan-idle');
await inp('parry', true); await page.waitForTimeout(550);
await shot('s-pan-guard');
// Caméra 2 : côté ennemi, face au chevalier — le bol de la poêle doit faire face au spectateur.
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  ctx.loop.removeSystem?.('showcase');
  ctx.loop.addSystem('enemycam', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    T.cameras[0].position.set(me[0] + dx/l*3.2, me[1] + 1.1, me[2] + dz/l*3.2);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
  }, 900);
});
await page.waitForTimeout(300);
await shot('s-pan-guard-front');
await page.evaluate(() => { window.ctx.loop.removeSystem?.('enemycam'); });
await inp('parry', false); await page.waitForTimeout(400);
await inp('fire', true); await page.waitForTimeout(500);
await inp('fire', false); await page.waitForTimeout(300);
await shot('s-pan-bash');
await page.waitForTimeout(700);
await shot('s-pan-after'); // juste après le bash : toujours en main

await pick(1); await page.waitForTimeout(1600);
await shot('s-stapler-idle');
await inp('fire', true); await page.waitForTimeout(430);
await shot('s-stapler-shoot');
await inp('fire', false); await page.waitForTimeout(800);

await pick(2); await page.waitForTimeout(1600);
await shot('s-duck-idle');
await inp('fire', true); await page.waitForTimeout(400);
await inp('fire', false); await page.waitForTimeout(250);
await shot('s-duck-release');
await page.waitForTimeout(2800);
await shot('s-duck-back');
console.log('done');
await browser.close();
