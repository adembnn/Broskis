// Trial #23 captures: the 3 scripted weapons, held and in flight, in a real fight.
// Usage: node tools/pipeline-3d/capture.mjs [--url http://localhost:5173]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const url = opt('--url', 'http://localhost:5173');
const OUT = 'reports/pipeline-3d-essai';
mkdirSync(OUT, { recursive: true });

async function up(u) { try { return (await fetch(u)).ok; } catch { return false; } }
let server;
if (!(await up(url))) {
  console.log('Serveur absent : lancement de Vite…');
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', '5173', '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 40 && !(await up(url)); i++) await new Promise((r) => setTimeout(r, 500));
}

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
const logs = [];
page.on('console', (m) => logs.push(`${m.type()}: ${m.text()}`));
page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));

await page.goto(url, { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });

// Loadout: the three trial weapons for both players, pulled from the catalogue.
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const ids = ['preset-frying-pan', 'preset-stapler', 'preset-rubber-duck'];
  const mk = (p) => ids.map((id, i) => ({ ...ARMES.find((w) => w.id === id), id: `${id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.waitForTimeout(1500);

const names = ['frying-pan', 'stapler', 'rubber-duck'];
for (let i = 0; i < 3; i++) {
  await page.evaluate((idx) => window.gameHooks.pickWeapon(idx), i);
  await page.waitForTimeout(400);
  await page.screenshot({ path: `${OUT}/${names[i]}-held.png` });
  // Throw it, catch it mid-flight.
  await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
  await page.waitForTimeout(250);
  await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
  await page.waitForTimeout(180);
  await page.screenshot({ path: `${OUT}/${names[i]}-flight.png` });
  await page.waitForTimeout(1200);
}

console.log(logs.filter((l) => /pipeline-3d|error|warn/i.test(l)).join('\n'));
await browser.close();
server?.kill();
