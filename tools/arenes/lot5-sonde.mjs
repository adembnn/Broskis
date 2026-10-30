// Lot 5 : sonde du moteur (?map=pool) : liste les matériaux des combattants et des armes en main, et teste l'origine de la dalle plate.
// Usage : node tools/arenes/lot5-sonde.mjs [--port 5196] [--out dossier] [--weapons catalogue]
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = join(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/lot5/sonde'));
const PORT = +opt('--port', '5196');
mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const context = await browser.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
const page = await context.newPage();
const log = [];
page.on('console', (m) => { if (m.type() === 'error') log.push(m.text().slice(0, 200)); });
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=high`, { waitUntil: 'load', timeout: 120000 });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: false, split: false, map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
await sleep(2500);
const info = await page.evaluate(() => {
  const scene = window.ctx.three.scene;
  const out = { armes: [], persos: [] };
  const hex = (c) => c ? '#' + c.getHexString() : null;
  scene.traverse((o) => {
    if (o.name && o.name.startsWith('arme-')) {
      const meshes = []; o.traverse((m) => { if (m.isMesh) meshes.push({ n: m.name, vis: m.visible && (() => { let p = m; while (p) { if (!p.visible) return false; p = p.parent; } return true; })(), col: hex(m.material?.color), map: !!m.material?.map }); });
      out.armes.push({ name: o.name, visible: o.visible, glb: window.ctx.state.players.flatMap((p) => p.weapons).find((w) => 'arme-' + w.id === o.name)?.model3d ?? null, meshes: meshes.slice(0, 6) });
    }
  });
  const seen = new Set();
  scene.traverse((o) => {
    if (o.isMesh && !o.userData.isOutline && o.material && !seen.has(o.uuid) && /Knight|Rogue/i.test(o.name)) {
      seen.add(o.uuid);
      out.persos.push({ n: o.name, col: hex(o.material.color), map: !!o.material.map, type: o.material.type, emi: hex(o.material.emissive) });
    }
  });
  out.players = window.ctx.state.players.map((p) => p.weapons.map((w) => `${w.id}|${w.name}|${w.model3d ?? 'SANS MODELE'}`));
  return out;
});
writeFileSync(join(OUT, 'sonde.json'), JSON.stringify(info, null, 1));
console.log(JSON.stringify(info, null, 1).slice(0, 6000));
console.log('erreurs console', log.length, log.slice(0, 3));
await browser.close();
