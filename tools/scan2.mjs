// Scan euler commun : scanne une arme donnée (name, catégorie) côte caméra fixe 3/4 avant droit.
import { chromium } from 'playwright';
const WPN = process.argv[2] || 'preset-frying-pan';
const CAT = process.argv[3] || 'shield';
const TAG = process.argv[4] || WPN.split('-')[1];
const EULERS = JSON.parse(process.argv[5] || '[[0,0,0],[-0.7,0.5,0],[0.7,0,0],[-1.57,0,0],[1.57,0,0],[0,-0.7,0],[0,0.7,0],[0,0,0.7],[0,0,-0.7]]');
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
await page.evaluate((wpn) => window.gameHooks.pickWeapon(['preset-frying-pan','preset-stapler','preset-rubber-duck'].indexOf(wpn)), WPN);
await page.waitForTimeout(1800);
await page.evaluate(() => {
  const ctx = window.ctx, T = ctx.three;
  // caméra fixe : 3/4 avant droit de P1 à hauteur de poitrine, ~2.2 m, cadre tout le corps
  ctx.loop.addSystem('trialcam', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    const fx = dx/l, fz = dz/l, rx = -fz, rz = fx; // avant + droite
    T.cameras[0].position.set(me[0] + fx*2.9 + rx*2.6, me[1] + 1.2, me[2] + fz*2.9 + rz*2.6);
    T.cameras[0].lookAt(me[0], me[1] + 0.9, me[2]);
  }, 900);
});
await page.waitForTimeout(400);
let i = 0;
for (const e of EULERS) {
  await page.evaluate(async ([cat, arr]) => { const { WEAPON_FX } = await import('/src/scene/weapons/tokens.ts'); const t = WEAPON_FX.glbHold[cat]; t[0]=arr[0]; t[1]=arr[1]; t[2]=arr[2]; }, [CAT, e]);
  await page.waitForTimeout(200);
  await page.screenshot({ path: `reports/weapon-in-hand/${TAG}-scan-${i}.png` });
  console.log(i, JSON.stringify(e)); i++;
}
await browser.close();
