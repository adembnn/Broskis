// Exporte les atlas de texture de la piscine (pour savoir ce que contient chaque matériau). Usage : node tools/arenes/nuit-atlas.mjs [port] [dossier]
import { chromium } from 'playwright';
import { writeFileSync, mkdirSync } from 'node:fs';
const PORT = process.argv[2] ?? '5201'; const OUT = process.argv[3] ?? 'reports/arenes-v1/nuit/outils-atlas';
mkdirSync(OUT, { recursive: true });
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 } })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
const out = await page.evaluate(() => {
  const res = {}; const seen = new Set();
  window.ctx.three.scene.traverse((o) => { if (!o.isMesh || !o.name.startsWith('pool-')) return; const m = o.material; const t = m.map; if (!t?.image || seen.has(o.name.split('-')[1])) return; seen.add(o.name.split('-')[1]);
    const c = document.createElement('canvas'); c.width = t.image.width; c.height = t.image.height; c.getContext('2d').drawImage(t.image, 0, 0); res[o.name.split('-')[1]] = c.toDataURL('image/png'); });
  return res;
});
for (const [k, v] of Object.entries(out)) writeFileSync(`${OUT}/${k}.png`, Buffer.from(v.split(',')[1], 'base64'));
console.log(Object.keys(out));
await browser.close();
