import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 800 } });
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
await page.evaluate(async () => {
  const ctx = window.ctx, T = ctx.three;
  const THREE = await import('/node_modules/three/build/three.module.js');
  const marker = new THREE.Mesh(new THREE.SphereGeometry(0.05), new THREE.MeshBasicMaterial({ color: '#ff0000', toneMapped: false }));
  T.scene.add(marker);
  const { registry } = await import('/src/scene/registry.ts');
  ctx.loop.addSystem('mark', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    const dx = foe[0]-me[0], dz = foe[2]-me[2], l = Math.hypot(dx,dz) || 1;
    T.cameras[0].position.set(me[0] + dx/l*3.2, me[1] + 1.0, me[2] + dz/l*3.2);
    T.cameras[0].lookAt(me[0], me[1] + 0.85, me[2]);
    const s = registry.handSlotsL[0];
    if (s) { const v = s.getWorldPosition(new THREE.Vector3()); marker.position.copy(v); }
  }, 900);
});
const CLIPS = ['guardHold','blockHit2','melee2hIdle','holdA','holdB','holdC','magicRaise','bowAim','useItem','interact'];
for (const c of CLIPS) {
  await page.evaluate(async (name) => {
    const { WEAPON_FX } = await import('/src/scene/weapons/tokens.ts');
    WEAPON_FX.clips.shield.guard = name;
    const g = WEAPON_FX.guardOffset; g.forward = 0; g.up = 0; g.side = 0;
    window.gameHooks.input(0, 'parry', false);
  }, c);
  await page.waitForTimeout(300);
  await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
  await page.waitForTimeout(700);
  await page.screenshot({ path: `reports/weapon-in-hand/clip-${c}.png` });
  console.log(c);
}
await browser.close();
