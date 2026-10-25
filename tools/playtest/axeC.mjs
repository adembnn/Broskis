// Axe C « fluidité » : build de prod sur :4173, émulation Pixel 7 paysage + CPU x4 (CDP),
// puis une passe sans ralentissement. Mesures : chargement, i/s, 1 % bas, pire image,
// tâches longues, appels de dessin/triangles (renderer.info), mémoire JS. Tailles dist/ et public/.
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync, appendFileSync } from 'node:fs';
import { join } from 'node:path';
import { PIXEL7, taillesParType, dort, ROOT } from './lib.mjs';

const URL = 'http://localhost:4173/';
const DIR = join(ROOT, 'reports', 'playtest', 'fluidite');
mkdirSync(DIR, { recursive: true });
const log = (l) => appendFileSync(join(DIR, 'console.txt'), `[${new Date().toISOString()}] ${l}\n`);
const MAPS = ['archipel', 'galion', 'cuisine'];
const resume = { url: URL, viewport: PIXEL7.viewport, passes: [] };

const INSTRUMENT = `(() => {
  window.__mes = { frames: [], longtasks: 0, t0: performance.now() };
  let last = performance.now();
  const loop = (t) => { window.__mes.frames.push(t - last); last = t; requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 50) window.__mes.longtasks++; }).observe({ type: 'longtask', buffered: true }); } catch {}
})()`;

async function passe(cpuRate) {
  const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling'] });
  const context = await browser.newContext(PIXEL7);
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log(`[cpu x${cpuRate}] console.${m.type()} ${m.text()}`); });
  page.on('pageerror', (e) => log(`[cpu x${cpuRate}] pageerror ${String(e).slice(0, 400)}`));
  page.on('requestfailed', (r) => log(`[cpu x${cpuRate}] requestfailed ${r.url()}`));
  if (cpuRate > 1) {
    const cdp = await context.newCDPSession(page);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpuRate });
  }
  const p = { cpuRate, chargement: {}, matchs: [] };
  const tNav = Date.now();
  await page.goto(URL, { waitUntil: 'load', timeout: 180000 });
  p.chargement.navigationMs = Date.now() - tNav;
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 180000 });
  p.chargement.jeuPretMs = Date.now() - tNav;
  await page.evaluate(INSTRUMENT);
  await page.waitForFunction(() => window.__mes.frames.length > 3, null, { timeout: 60000 }).catch(() => {});
  p.chargement.premierRenduMs = Date.now() - tNav;

  for (const map of MAPS) {
    const t0 = Date.now();
    await page.evaluate((map) => {
      window.__bot?.simHuman?.(true, 7);
      window.__mes.frames = []; window.__mes.longtasks = 0;
      window.gameHooks.setSeed(7);
      window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map });
    }, map);
    // Jouable = phase fight.
    await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
    p.chargement[`premierCombatJouableMs_${map}`] = p.chargement[`premierCombatJouableMs_${map}`] || (Date.now() - tNav);
    await page.evaluate(() => { window.__mes.frames = []; window.__mes.longtasks = 0; });
    await dort(60000);
    const mes = await page.evaluate(() => {
      const f = window.__mes.frames.slice(1); // sans le premier delta
      const info = window.ctx.three?.renderer?.info;
      return {
        frames: f, longtasks: window.__mes.longtasks,
        drawCalls: info?.render?.calls ?? null, triangles: info?.render?.triangles ?? null,
        memoireOctets: performance.memory?.usedJSHeapSize ?? null,
        phase: window.ctx.state.phase, winner: window.ctx.state.winner,
      };
    });
    const tri = mes.frames.filter((d) => d > 0 && d < 5000).sort((a, b) => a - b);
    const pct1 = Math.max(1, Math.floor(tri.length * 0.01));
    const low1 = tri.slice(-pct1);
    p.matchs.push({
      map, dureeReelleMs: Date.now() - t0, phase: mes.phase, winner: mes.winner,
      images: tri.length,
      fpsMoyen: tri.length ? +(1000 / (tri.reduce((a, b) => a + b, 0) / tri.length)).toFixed(1) : null,
      fps1pctBas: low1.length ? +(1000 / (low1.reduce((a, b) => a + b, 0) / low1.length)).toFixed(1) : null,
      pireImageMs: tri.length ? +tri[tri.length - 1].toFixed(1) : null,
      tachesLongues50ms: mes.longtasks,
      drawCalls: mes.drawCalls, triangles: mes.triangles, memoireOctets: mes.memoireOctets,
    });
    await page.screenshot({ path: join(DIR, `cpu${cpuRate}-${map}.png`) }).catch(() => {});
  }
  await browser.close();
  return p;
}

try {
  resume.passes.push(await passe(4));
  resume.passes.push(await passe(1));
} catch (e) {
  resume.crash = String(e).slice(0, 500);
}
resume.tailles = { dist: taillesParType(join(ROOT, 'dist')), public: taillesParType(join(ROOT, 'public')) };
writeFileSync(join(DIR, 'resume.json'), JSON.stringify(resume, null, 2));
writeFileSync(join(DIR, 'LISEZMOI.md'), `# Axe C · fluidité
- URL : ${URL} (build de prod via \`npm run demo\` : vite build + vite preview).
- Émulation : Pixel 7 paysage (${PIXEL7.viewport.width}x${PIXEL7.viewport.height}, dsf ${PIXEL7.deviceScaleFactor}) ; passe 1 avec ralentissement CPU x4 (CDP Emulation.setCPUThrottlingRate), passe 2 sans.
- Joué : navigation puis pour chaque arène (archipel, galion, cuisine) un match de 60 s vs AI medium, P1 piloté par simHuman(seed 7).
- Mesures : chargement (navigation → jeu prêt → premier rAF → premier combat jouable), par match : i/s moyen (moyenne des deltas rAF), 1 % bas (moyenne des 1 % pires deltas), pire image, tâches longues > 50 ms (PerformanceObserver longtask), drawCalls/triangles de renderer.info.render (image courante en fin de match), usedJSHeapSize.
- Limites : rAF headless n'est pas vsync-cadencé comme un vrai écran (les i/s sont des durées de frame, pas un affichage) ; drawCalls relevés en fin de match = global renderer.info.render.calls (les 2 vues ne sont pas séparées ici) ; performance.memory est Chromium only ; le CPU x4 d'une machine de bureau ≠ SoC Pixel 7 réel ; 60 s par map, pas un match complet jusqu'au KO.
`);
console.log('Axe C terminé.');
