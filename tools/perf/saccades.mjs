// Saccades (défaut 19 de R7) : un match contre le bot Moyen sur l'Archipel, sur le build de production,
// Pixel 7 paysage émulé, processeur ralenti 4 fois (CDP Emulation.setCPUThrottlingRate).
// Mesure : i/s moyen, 1 % bas, pire image, tâches de plus de 50 ms, erreurs et avertissements en console.
// Option --diag : passe séparée (perturbe le temps, donc chiffres de fluidité non comparables) qui compte les
// exceptions levées même rattrapées (Debugger) et les déchets mémoire en Mo/s (HeapProfiler échantillonné).
// Usage : node tools/perf/saccades.mjs [--url http://localhost:4182/] [--secs 60] [--label avant] [--diag]
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { PIXEL7, ROOT, dort } from '../playtest/lib.mjs';

const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : d; };
const URL = opt('url', 'http://localhost:4182/');
const SECS = +opt('secs', '60');
const LABEL = opt('label', 'mesure');
const DIAG = args.includes('--diag');
const CPU = 4;
const DIR = join(ROOT, 'reports', 'perf', 'saccades');
mkdirSync(DIR, { recursive: true });

const INSTRUMENT = `(() => {
  window.__mes = { frames: [], longtasks: 0 };
  let last = performance.now();
  const loop = (t) => { const d = t - last; window.__mes.frames.push(d); if (d > 300 && window.__mes.trous) window.__mes.trous.push([+((t - window.__mes.t0) / 1000).toFixed(1), Math.round(d)]); last = t; requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 50) window.__mes.longtasks++; }).observe({ type: 'longtask', buffered: false }); } catch {}
  // Programmes WebGL liés (shaders compilés) : compteur remis à zéro au début de la mesure.
  window.__mes.liens = 0; window.__mes.liensT = [];
  try { const gl = window.ctx.three.renderer.getContext(); const link = gl.linkProgram.bind(gl);
    gl.linkProgram = (p) => { window.__mes.liens++; if (window.__mes.t0 && window.__mes.liensT.length < 60) window.__mes.liensT.push(+((performance.now() - window.__mes.t0) / 1000).toFixed(1)); return link(p); }; } catch {}
  // Événements de map (chute d'anneau, catapulte…) datés, pour relier un pic à sa cause.
  window.__mes.evts = [];
  try { const emit = window.ctx.bus.emit.bind(window.ctx.bus); window.ctx.bus.emit = (n, p) => {
    if (window.__mes.t0 && /^(map:|prop:|ko|stock)/.test(n)) window.__mes.evts.push([+((performance.now() - window.__mes.t0) / 1000).toFixed(1), n, p?.kind ?? p?.propId ?? '']);
    return emit(n, p); }; } catch {}
  // Images de plus de 150 ms : quand (s depuis le début de la mesure) et quels scripts (Long Animation Frames).
  window.__mes.pics = [];
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 150) window.__mes.pics.push({
    t: +((e.startTime - (window.__mes.t0 ?? 0)) / 1000).toFixed(1), ms: Math.round(e.duration), bloque: Math.round(e.blockingDuration ?? 0),
    rendu: Math.round((e.startTime + e.duration) - (e.renderStart || e.startTime + e.duration)),
    scripts: [...(e.scripts ?? [])].sort((a, b) => b.duration - a.duration).slice(0, 3).map((s) => \`\${Math.round(s.duration)}ms \${s.invoker} \${s.sourceFunctionName}@\${(s.sourceURL || '').split('/').pop()}:\${s.sourceCharPosition}\`) }); })
    .observe({ type: 'long-animation-frame', buffered: false }); } catch {}
})()`;

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default',
  '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
const context = await browser.newContext(PIXEL7);
const page = await context.newPage();
const console_ = { erreurs: 0, avertissements: 0, exceptionsPage: 0, exemples: [] };
let compter = false;
const note = (k, txt) => { if (!compter) return; console_[k]++; if (console_.exemples.length < 12) console_.exemples.push(`${k}: ${txt.slice(0, 200)}`); };
page.on('console', (m) => { if (m.type() === 'error') note('erreurs', m.text()); else if (m.type() === 'warning') note('avertissements', m.text()); });
page.on('pageerror', (e) => note('exceptionsPage', String(e)));
page.on('response', (r) => { if (r.status() >= 400 && compter && console_.exemples.length < 12) console_.exemples.push(`http ${r.status()} ${r.url()}`); });

const cdp = await context.newCDPSession(page);
await cdp.send('Emulation.setCPUThrottlingRate', { rate: CPU });
await page.goto(URL, { waitUntil: 'load', timeout: 180000 });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 180000 });
await page.evaluate(INSTRUMENT);
await page.evaluate(() => {
  window.__bot?.simHuman?.(true, 7);
  window.gameHooks.setSeed(7);
  window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'archipel' });
});
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });

// Passe diagnostic : exceptions rattrapées comprises, et allocations.
let exceptionsRattrapees = null; const raisons = new Map();
if (DIAG) {
  exceptionsRattrapees = 0;
  await cdp.send('Debugger.enable');
  cdp.on('Debugger.paused', async (e) => {
    if (e.reason === 'exception' || e.reason === 'promiseRejection') {
      exceptionsRattrapees++;
      const d = e.data?.description?.split('\n')[0]?.slice(0, 120) ?? '?';
      raisons.set(d, (raisons.get(d) ?? 0) + 1);
    }
    cdp.send('Debugger.resume').catch(() => {});
  });
  await cdp.send('Debugger.setPauseOnExceptions', { state: 'all' });
  await cdp.send('HeapProfiler.enable');
  await cdp.send('HeapProfiler.startSampling', { samplingInterval: 8192, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
}

await page.evaluate(() => { window.__mes.frames = []; window.__mes.longtasks = 0; window.__mes.pics = []; window.__mes.trous = []; window.__mes.t0 = performance.now(); window.__mes.liens = 0; window.__mes.liensT = [];
  window.__mes.prog0 = window.ctx.three?.renderer?.info?.programs?.length ?? null;
  window.__mes.progIds = new Set((window.ctx.three?.renderer?.info?.programs ?? []).map((p) => p.id)); });
compter = true;
const t0 = Date.now();
await dort(SECS * 1000);
compter = false;
const mes = await page.evaluate(() => ({ frames: window.__mes.frames.slice(1), longtasks: window.__mes.longtasks, pics: window.__mes.pics, trous: window.__mes.trous, evts: window.__mes.evts.slice(0, 40),
  liens: window.__mes.liens, liensT: window.__mes.liensT, progNouveaux: (window.ctx.three?.renderer?.info?.programs ?? []).filter((p) => !window.__mes.progIds.has(p.id)).map((p) => p.name),
  prog0: window.__mes.prog0, prog1: window.ctx.three?.renderer?.info?.programs?.length ?? null,
  phase: window.ctx.state.phase, memoire: performance.memory?.usedJSHeapSize ?? null }));
const duree = (Date.now() - t0) / 1000;

let allocs = null;
if (DIAG) {
  await cdp.send('Debugger.setPauseOnExceptions', { state: 'none' });
  const { profile } = await cdp.send('HeapProfiler.stopSampling');
  const parFn = new Map(); let total = 0;
  const visite = (n, pile) => {
    const cf = n.callFrame;
    const ici = cf.url.includes('/src/') || cf.url.includes('/assets/') ? `${cf.functionName || '(anonyme)'}:${cf.lineNumber + 1}` : null;
    const p2 = ici ? [...pile, ici] : pile;
    if (n.selfSize) { total += n.selfSize; const k = `${cf.functionName || '(anonyme)'} < ${p2.slice(-3).reverse().join(' < ')}`; parFn.set(k, (parFn.get(k) ?? 0) + n.selfSize); }
    for (const c of n.children) visite(c, p2);
  };
  visite(profile.head, []);
  allocs = { totalMoParS: +(total / 1048576 / duree).toFixed(2),
    top: [...parFn.entries()].sort((a, b) => b[1] - a[1]).slice(0, 20).map(([k, o]) => `${(o / 1048576 / duree).toFixed(3)} Mo/s  ${k}`) };
}

const tri = mes.frames.filter((d) => d > 0 && d < 5000).sort((a, b) => a - b);
const n1 = Math.max(1, Math.floor(tri.length * 0.01));
const bas = tri.slice(-n1);
const moy = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const r = {
  label: LABEL, url: URL, cpu: CPU, secs: SECS, diag: DIAG, phaseFin: mes.phase, images: tri.length,
  fpsMoyen: +(1000 / moy(tri)).toFixed(1),
  fps1pctBas: +(1000 / moy(bas)).toFixed(1),
  pireImageMs: +tri[tri.length - 1].toFixed(1),
  imageMedianeMs: +tri[Math.floor(tri.length / 2)].toFixed(1),
  imagesSup100ms: tri.filter((d) => d > 100).length,
  tachesSup50ms: mes.longtasks,
  /** Programmes WebGL vivants au début et à la fin de la mesure (un écart = des shaders compilés en combat). */
  programmesCompilesEnCombat: mes.liens, /** Quand (s) : */ compilesA: mes.liensT, programmesDebut: mes.prog0, programmesFin: mes.prog1,
  /** Programmes vivants à la fin qui n'existaient pas au début de la mesure (nom = type de matériau). */
  programmesNouveaux: mes.progNouveaux,
  pics150ms: mes.pics,
  /** Écarts de plus de 300 ms entre deux images : [s depuis le début, ms]. */
  trous300ms: mes.trous,
  evenementsMap: mes.evts,
  console: console_,
  exceptionsRattrapees, raisonsExceptions: Object.fromEntries([...raisons.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8)),
  allocs, memoireFinOctets: mes.memoire,
};
writeFileSync(join(DIR, `${LABEL}.json`), JSON.stringify(r, null, 2));
console.log(JSON.stringify({ ...r, console: { ...console_, exemples: console_.exemples.slice(0, 5) } }, null, 2));
await browser.close();
