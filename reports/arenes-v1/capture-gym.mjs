// Captures du gymnase #13 (jalon statique) : vue d'ensemble, caméra de jeu au bord du ring,
// paysage téléphone. Le serveur Vite doit tourner sur 5194.
import { chromium, devices } from 'playwright';
import { mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
mkdirSync(join(DIR, 'captures'), { recursive: true });
const URL = 'http://localhost:5194/?map=gym';
const erreurs = [];

async function page(browser, vp, phone = {}) {
  const p = await (phone.isMobile ? browser.newContext(phone).then((c) => c.newPage()) : browser.newPage({ viewport: vp }));
  p.on('console', (m) => { if (m.type() === 'error') erreurs.push(m.text()); });
  p.on('pageerror', (e) => erreurs.push(String(e)));
  return p;
}

async function combat(p, secs) {
  await p.goto(URL);
  await p.waitForFunction(() => window.gameHooks?.startMatch);
  await p.evaluate(() => window.gameHooks.startMatch({ map: 'gym', vsAI: true, seed: 7 }));
  await p.waitForFunction(() => window.gameState?.phase === 'fight', { timeout: 15000 });
  // un peu de jeu pour que la caméra et les persos se placent
  await p.evaluate(async (secs) => {
    const h = window.gameHooks;
    const t0 = performance.now();
    while (performance.now() - t0 < secs * 1000) {
      const a = (performance.now() - t0) / 500;
      h.input(0, 'left', Math.sin(a) > 0); h.input(0, 'right', Math.sin(a) <= 0);
      if (Math.random() < 0.05) h.input(0, 'fire', true), h.input(0, 'fire', false);
      if (Math.random() < 0.03) h.input(0, 'jump', true), h.input(0, 'jump', false);
      await new Promise((r) => setTimeout(r, 80));
    }
    h.input(0, 'left', false); h.input(0, 'right', false);
  }, secs);
}

const browser = await chromium.launch();
try {
  const p1 = await page(browser, { width: 1600, height: 900 });
  await combat(p1, 4);
  await p1.screenshot({ path: join(DIR, 'captures', 'gym-1-vue.png') });
  await p1.evaluate(async () => { const h = window.gameHooks; h.input(0, 'up', true); await new Promise((r) => setTimeout(r, 900)); h.input(0, 'up', false); });
  await p1.waitForTimeout(400);
  await p1.screenshot({ path: join(DIR, 'captures', 'gym-2-combat.png') });
  console.log('phase:', await p1.evaluate(() => window.gameState.phase),
    'arena:', await p1.evaluate(() => JSON.stringify(window.gameState.arena ?? null)));
  await p1.close();

  const p2 = await page(browser, null, devices['Pixel 7 landscape']);
  await combat(p2, 3);
  await p2.screenshot({ path: join(DIR, 'captures', 'gym-3-telephone.png') });
  await p2.close();
} finally {
  await browser.close();
}
console.log(erreurs.length ? `ERREURS:\n${erreurs.join('\n')}` : 'OK: zéro erreur console');
process.exit(erreurs.length ? 1 : 0);
