// Inspecte les maillages de la piscine dans le moteur (noms, matériaux, texture, couleur, nombre de triangles). Usage : node tools/arenes/nuit-inspect.mjs [port]
import { chromium } from 'playwright';
const PORT = process.argv[2] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 } })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&fond=c4`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
const out = await page.evaluate(() => {
  const rows = [];
  window.ctx.three.scene.traverse((o) => {
    if (!o.isMesh || !o.name.startsWith('pool-')) return;
    const m = o.material; const tris = (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
    rows.push({ name: o.name, type: m.type, color: m.color?.getHexString(), map: m.map ? `${m.map.image?.width}x${m.map.image?.height}` : null, emissive: m.emissive?.getHexString?.(), tris, shadow: o.receiveShadow });
  });
  const lights = []; window.ctx.three.scene.traverse((o) => { if (o.isLight) lights.push({ t: o.type, i: o.intensity, c: o.color.getHexString(), p: o.position.toArray().map((v) => +v.toFixed(1)), cast: o.castShadow }); });
  return { rows, lights, exp: window.ctx.three.renderer.toneMappingExposure, bg: window.ctx.three.scene.background?.getHexString() };
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
