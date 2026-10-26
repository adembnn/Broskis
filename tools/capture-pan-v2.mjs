// Captures pan-v2 : vraie poêle glb tenue par la poignée (fiches #23 v2 + #30).
// Usage : node tools/capture-pan-v2.mjs [--url http://localhost:5201] [--out reports/pipeline-3d-essai/v2]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const url = opt('--url', 'http://localhost:5201');
const OUT = opt('--out', 'reports/pipeline-3d-essai/v2');
mkdirSync(OUT, { recursive: true });

async function up(u) { try { return (await fetch(u)).ok; } catch { return false; } }
let server;
if (!(await up(url))) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', '5201', '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 40 && !(await up(url)); i++) await new Promise((r) => setTimeout(r, 500));
}

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
const logs = [];
page.on('console', (m) => { const t = m.text(); if (m.type() === 'error' || t.includes('trial')) logs.push(`${m.type()}: ${t}`); });
page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));

await page.goto(url, { waitUntil: 'load', timeout: 20000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 15000 });
await page.evaluate(async () => {
  const { ARMES } = await import('/src/gameplay/catalogue/armes.ts');
  const pan = ARMES.find((w) => w.id === 'preset-frying-pan');
  const stapler = ARMES.find((w) => w.id === 'preset-stapler');
  const duck = ARMES.find((w) => w.id === 'preset-rubber-duck');
  const mk = (p) => [pan, stapler, duck].map((w, i) => ({ ...w, id: `${w.id}-p${p}-${i}` }));
  window.gameHooks.startMatch({ weapons: [mk(0), mk(1)], vsAI: true, split: false, seed: 7 });
});
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 15000 });
await page.waitForTimeout(1500);

const shot = async (n) => page.screenshot({ path: `${OUT}/${n}.png` });
const cam = async (s) => { await page.evaluate((x) => window.gameHooks.animCamera(0, x), s); await page.waitForTimeout(450); };

await page.evaluate(() => window.gameHooks.pickWeapon(0));
await page.waitForTimeout(800);
await cam('threeQuarter'); await shot('pan-v2-idle-close');
await cam('front'); await shot('pan-v2-turntable'); // 3/4-ish frontal, lecture de face
await page.evaluate(() => window.gameHooks.animCamera(0, 'side')); await page.waitForTimeout(450);
await shot('pan-v2-idle-wide');
await page.evaluate(() => window.gameHooks.input(0, 'right', true));
await page.waitForTimeout(450); await shot('pan-v2-run');
await page.evaluate(() => window.gameHooks.input(0, 'right', false));
await page.waitForTimeout(250);
await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
await page.waitForTimeout(600); await shot('pan-v2-charge');
await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
await page.waitForTimeout(250); await shot('pan-v2-throw');
await page.waitForTimeout(1400);
await page.evaluate(() => window.gameHooks.input(0, 'parry', true));
await page.waitForTimeout(300); await shot('pan-v2-guard');
await page.evaluate(() => window.gameHooks.input(0, 'parry', false));

console.log(logs.join('\n') || 'aucune erreur console');
await browser.close();
server?.kill();
