// Captures du gymnase tel que le moteur le charge (?map=gym, public/assets/arenas/gym.glb de la branche). Lecture seule.
// Usage : node tools/audit_gym_moteur.mjs <dossier-sortie>
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
const OUT = process.argv[2] || 'reports/arenes-v1/assets-3d/gymnase/moteur';
mkdirSync(OUT, { recursive: true });
const PORT = 5197;
const url = `http://localhost:${PORT}/?map=gym&demo=1`;
const up = async (u) => { try { return (await fetch(u)).ok; } catch { return false; } };
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { stdio: 'ignore' });
for (let i = 0; i < 60 && !(await up(`http://localhost:${PORT}/`)); i++) await new Promise((r) => setTimeout(r, 500));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await (await browser.newContext({ viewport: { width: 1600, height: 900 } })).newPage();
const log = [];
page.on('console', (m) => ['error', 'warning'].includes(m.type()) && log.push(m.type() + ': ' + m.text()));
page.on('pageerror', (e) => log.push('pageerror: ' + e.message));
try {
  await page.goto(url, { waitUntil: 'load' });
  await page.waitForFunction(() => window.gameHooks && window.gameState, null, { timeout: 30000 });
  await page.evaluate(() => window.gameHooks.startMatch({ split: false }));
  await page.waitForTimeout(6000);
  const st = await page.evaluate(() => ({ phase: window.gameState.phase, mapId: window.gameState.mapId }));
  console.log('etat', JSON.stringify(st));
  await page.screenshot({ path: `${OUT}/m1_depart.png` });
  const info = await page.evaluate(() => { const r = window.__renderer || null; return r ? JSON.stringify(r.info.render) : null; });
  console.log('render.info', info);
  const keys = ['up', 'left', 'right', 'down'];
  let n = 2;
  for (const k of ['up', 'left', 'down', 'right']) {
    await page.evaluate((k) => window.gameHooks.input(0, k, true), k);
    await page.waitForTimeout(1500);
    await page.evaluate((k) => window.gameHooks.input(0, k, false), k);
    await page.screenshot({ path: `${OUT}/m${n++}_${k}.png` });
  }
} catch (e) { console.log('ERREUR', e.message); }
console.log(log.slice(0, 15).join('\n'));
await browser.close();
server.kill();
