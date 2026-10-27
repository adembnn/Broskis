// COPIE de tools/perf/telephone.mjs (fiche #16) : même mesure, mais le combat oppose le héros à Gary (glb du boss).
// Le serveur de DEV doit être lancé (--url http://localhost:5341/) : l'import du catalogue passe par /src.
// Téléphone simulé (fiche #27) : juge la perf de la v1 sur un téléphone de milieu de gamme,
// le Samsung Galaxy A55 (Exynos 1480, GPU Xclipse 530, écran 2340x1080), SANS téléphone réel,
// sans ferme d'appareils ni émulateur Android. Tout tourne dans Playwright Chromium sur ce PC.
//
// Ce qui est simulé :
//   - l'écran exact (832x384 CSS × 2.8125 ≈ 2340x1080 pixels physiques, tactile, paysage) ;
//   - le processeur, ralenti via CDP Emulation.setCPUThrottlingRate à un taux CALIBRÉ
//     (voir --calibrer ci-dessous) pour que ce PC donne le même score JetStream 2 qu'un Exynos 1480.
//     Si ce PC n'est pas plus rapide que le téléphone, aucun frein n'est appliqué (résultat
//     pessimiste pour des téléphones plus puissants).
// Ce qui N'EST PAS simulé : la vitesse du GPU. Chromium dessine avec le GPU du PC (ou SwiftShader),
// jamais à la vitesse d'un Xclipse 530. À la place, on compte la CHARGE GPU par image (appels de dessin,
// triangles, pixels, programmes liés, textures) et on la compare à un budget propre à cette classe de
// GPU : un juge déterministe, pas une simulation d'images par seconde.
//
// Calibration CPU : `--calibrer` lance JetStream 2.0 (https://browserbench.org/JetStream2.0/) dans ce
// même Chromium, non ralenti puis ralenti au taux calculé. Cible : 103.6 points, score publié du
// Galaxy A55 (JetStream 2 = 103.576, source : test de lancement mobil.se 2024). Le résultat est écrit
// dans tools/perf/telephone.calibration.json (fichier par-PC, gitignoré) ; la mesure refuse de
// tourner sans lui. Le taux est recalculé à chaque mesure (score non ralenti / cible), donc changer
// de téléphone de référence ne demande pas de recalibrer.
//
// Le jeu testé est le BUILD DE PRODUCTION servi par `vite preview` lancé ici-même sur le port 4182
// (même serveur que tools/perf/saccades.mjs, sauf qu'ici le script le démarre et l'arrête lui-même ;
// faire `npm run build` avant si dist/ est périmé).
//
// Usage : node tools/perf/telephone.mjs [--secs 60] [--label mesure] [--url http://localhost:4182/]
//         node tools/perf/telephone.mjs --calibrer
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { cpus } from 'node:os';
import { ROOT, dort } from '../playtest/lib.mjs';

const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : d; };
const CALIBRER = args.includes('--calibrer');
const PORT = 4182;
const URL = opt('url', `http://localhost:${PORT}/`);
const SECS = +opt('secs', '60');
const LABEL = opt('label', 'mesure');
// Arsenal du match mesuré : --weapons id1,id2,id3 ajoute `?weapons=...` à l'URL testée (lu par defaultArsenal
// dans tuning.ts). Défaut : arsenal par défaut inchangé.
const WEAPONS = opt('weapons', '').split(',').map((s) => s.trim()).filter(Boolean);
const DIR = join(ROOT, 'reports', 'perf', 'telephone');
const CALIBRE = join(ROOT, 'tools', 'perf', 'telephone.calibration.json');
mkdirSync(DIR, { recursive: true });

// Profil fixe du Galaxy A55 : écran 2340x1080 physique ≈ 832x384 CSS à deviceScaleFactor 2.8125.
const GALAXYA55 = {
  viewport: { width: 832, height: 384 },
  deviceScaleFactor: 2.8125,
  isMobile: true,
  hasTouch: true,
  userAgent: 'Mozilla/5.0 (Linux; Android 14; SM-A556B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36',
};

// Score JetStream 2 visé pour un Exynos 1480 sous Chrome récent : 103.6 points.
// Source publiée : Galaxy A55, JetStream 2 = 103.576 (test de lancement mobil.se, 2024).
const JETSTREAM_CIBLE = 103.6;
// Fourchette acceptée pour la passe de vérification (±15 % autour de la cible).
const JETSTREAM_MIN = 88, JETSTREAM_MAX = 119;
const JETSTREAM_TIMEOUT_MS = 20 * 60 * 1000; // au-delà on arrête plutôt que d'inventer un chiffre.

// Budget (brouillon de la fiche #9 pour le CPU, classe Xclipse 530 pour le GPU).
// Chaque limite porte sa raison.
const BUDGET = {
  fpsMoyen: 30,             // #9 : jouable sur milieu de gamme, sous les 60 du PC.
  fps1pctBas: 20,           // #9 : les pires images restent au-dessus du saccadé.
  pireImageMs: 250,         // #9 : aucun gel d'un quart de seconde en combat.
  tachesSup50ms: 5,         // #9 : presque aucune tâche longue par match.
  premierCombatMs: 8000,    // #9 : du chargement de la page au combat jouable en 8 s.
  appelsP95: 300,           // estimation ×3 du budget Mali-G52 (Manhattan 70 vs 22 i/s), pas mesuré.
  trianglesP95: 450000,     // estimation ×3 du budget Mali-G52 (Manhattan 70 vs 22 i/s), pas mesuré.
  pixelsP95: 3 * 2340 * 1080,// ~3 écrans physiques par image (scène + post-traitement + HUD).
  liensApres2s: 0,          // aucun shader compilé en combat : un lien = une saccade garantie.
  erreursConsole: 0,        // zéro erreur console / exception de page.
};

const LAUNCH_ARGS = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default',
  '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'];

async function serveurPreview() {
  const up = async () => { try { return (await fetch(URL)).ok; } catch { return false; } };
  if (await up()) return null; // déjà servi (ex. un preview lancé à la main) : on le réutilise.
  if (!existsSync(join(ROOT, 'dist', 'index.html'))) {
    console.error('Pas de build : faire `npm run build` avant.');
    process.exit(1);
  }
  const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', 'preview', '--port', String(PORT), '--strictPort'],
    { cwd: ROOT, stdio: 'ignore' });
  for (let i = 0; i < 60 && !(await up()); i++) await dort(500);
  if (!(await up())) { server.kill(); console.error(`vite preview injoignable sur ${URL}`); process.exit(1); }
  console.log(`vite preview lancé (PID ${server.pid}) sur ${URL}`);
  return server;
}

async function scoreJetStream(rate) {
  const browser = await chromium.launch({ args: LAUNCH_ARGS });
  const context = await browser.newContext(GALAXYA55);
  const page = await context.newPage();
  if (rate > 1) {
    const cdp = await context.newCDPSession(page);
    await cdp.send('Emulation.setCPUThrottlingRate', { rate });
  }
  const t0 = Date.now();
  await page.goto('https://browserbench.org/JetStream2.0/', { waitUntil: 'load', timeout: 120000 });
  await page.waitForSelector('.button', { timeout: 120000 });
  await page.click('.button');
  await page.waitForSelector('#result-summary.done .score', { timeout: JETSTREAM_TIMEOUT_MS });
  const txt = await page.textContent('#result-summary.done .score');
  const score = parseFloat(String(txt).replace(',', '.').replace(/[^0-9.]/g, ''));
  const dureeMin = +((Date.now() - t0) / 60000).toFixed(1);
  await browser.close();
  return { score, dureeMin };
}

if (CALIBRER) {
  console.log(`JetStream 2.0 non ralenti (cible Galaxy A55 : ${JETSTREAM_CIBLE} pts)…`);
  const libre = await scoreJetStream(1);
  if (!Number.isFinite(libre.score) || libre.score <= 0) { console.error('Score JetStream illisible :', libre.score); process.exit(1); }
  const rate = Math.max(1, Math.round((libre.score / JETSTREAM_CIBLE) * 10) / 10);
  console.log(`Score non ralenti : ${libre.score} pts en ${libre.dureeMin} min → taux de ralentissement ${rate}`);
  let lent = { score: null, dureeMin: null };
  let note = '';
  if (rate === 1) {
    note = 'ce PC n\'est pas plus rapide que le téléphone de référence : pas de frein CPU, pas de passe de vérification';
    console.log('Taux 1 : ce PC n\'est pas plus rapide que le téléphone de référence, pas de frein CPU. Passe de vérification sautée.');
  } else {
    console.log('Passe de vérification ralentie (peut prendre plusieurs minutes)…');
    lent = await scoreJetStream(rate);
    console.log(`Score ralenti ×${rate} : ${lent.score} pts en ${lent.dureeMin} min`);
    if (lent.score < JETSTREAM_MIN || lent.score > JETSTREAM_MAX) {
      const nouveau = Math.max(1, Math.round((rate * (JETSTREAM_CIBLE / lent.score)) * 10) / 10);
      note = `score hors ${JETSTREAM_MIN}–${JETSTREAM_MAX} : taux ajusté ${rate} → ${nouveau} (non revérifié)`;
      console.log(`Hors fourchette : taux ajusté à ${nouveau} (proportionnel, non revérifié).`);
    }
  }
  const cal = { rate, scoreUnthrottled: libre.score, scoreThrottled: lent.score, dureeMinUnthrottled: libre.dureeMin,
    dureeMinThrottled: lent.dureeMin, cible: JETSTREAM_CIBLE, date: new Date().toISOString(),
    cpuModel: cpus()[0]?.model ?? 'inconnu', note: note || undefined };
  writeFileSync(CALIBRE, JSON.stringify(cal, null, 2));
  console.log(`Écrit ${CALIBRE}\n` + JSON.stringify(cal, null, 2));
  process.exit(0);
}

// ─── Mesure ────────────────────────────────────────────────────────────────
if (!existsSync(CALIBRE)) {
  console.error('Pas de calibration CPU : lancer d\'abord `node tools/perf/telephone.mjs --calibrer`.');
  process.exit(1);
}
const cal = JSON.parse(readFileSync(CALIBRE, 'utf8'));
// Taux recalculé à chaque mesure depuis le score non ralenti du PC : changer de téléphone de
// référence (JETSTREAM_CIBLE) ne demande pas de recalibrer. cal.rate du fichier n'est qu'un repère.
const CPU = Math.max(1, Math.round((cal.scoreUnthrottled / JETSTREAM_CIBLE) * 10) / 10);
if (CPU === 1) console.log(`Ce PC n'est pas plus rapide que le téléphone de référence (score ${cal.scoreUnthrottled} vs cible ${JETSTREAM_CIBLE}) : aucun frein CPU appliqué, résultat pessimiste pour des téléphones plus puissants.`);
else console.log(`Taux CPU simulé : ×${CPU} (calibré le ${cal.date}, PC : ${cal.cpuModel})`);

const INSTRUMENT = `(() => {
  window.__mes = { frames: [], gpu: [], longtasks: 0 };
  let last = performance.now();
  const acc = { calls: 0, tris: 0, px: 0 };
  const loop = (t) => { const d = t - last; last = t; window.__mes.frames.push(d);
    window.__mes.gpu.push({ calls: acc.calls, tris: acc.tris, px: acc.px });
    acc.calls = 0; acc.tris = 0; acc.px = 0; requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 50) window.__mes.longtasks++; }).observe({ type: 'longtask', buffered: false }); } catch {}
  // Compteurs GPU : renderer.render est enrobé. autoReset = false + reset au début de CHAQUE render(),
  // ce qui conserve le comportement « info repart de 0 à chaque render() » attendu par le jeu
  // (src/core/ctx.ts lit info.render.calls juste après un render), tout en comptant chaque passe
  // (vues scindées, ombres, post-traitement compris).
  window.__mes.gpuOK = false; window.__mes.liens = 0; window.__mes.liensT = [];
  try {
    const r = window.ctx.three.renderer;
    r.info.autoReset = false;
    const v = { width: 0, height: 0, set(w, h) { this.width = w; this.height = h; return this; }, floor() { return this; } };
    const orig = r.render.bind(r);
    r.render = (s, c) => {
      r.info.reset();
      const rt = r.getRenderTarget();
      const tR = performance.now();
      const out = orig(s, c);
      const dR = performance.now() - tR;
      if (dR > 30 && window.__mes.t0) (window.__mes.rendersLents ??= []).push([+((tR - window.__mes.t0) / 1000).toFixed(1), Math.round(dR)]);
      acc.calls += r.info.render.calls; acc.tris += r.info.render.triangles;
      if (rt) acc.px += (rt.width || 0) * (rt.height || 0);
      else { r.getDrawingBufferSize(v); acc.px += v.width * v.height; }
      return out;
    };
    window.__mes.gpuOK = true;
    const gl = r.getContext(); const link = gl.linkProgram.bind(gl);
    gl.linkProgram = (p) => { window.__mes.liens++; if (window.__mes.t0) window.__mes.liensT.push(+((performance.now() - window.__mes.t0) / 1000).toFixed(1)); return link(p); };
  } catch {}
  // Événements de map (chute d'anneau, catapulte…) datés, pour relier un pic à sa cause.
  window.__mes.evts = [];
  try { const emit = window.ctx.bus.emit.bind(window.ctx.bus); window.ctx.bus.emit = (n, p) => {
    if (window.__mes.t0 && /^(map:|prop:|ko|stock|hit|fx|phase:|slowmo|projectile:|crate:|weapon:|countdown|fire|respawn|match:)/.test(n))
      window.__mes.evts.push([+((performance.now() - window.__mes.t0) / 1000).toFixed(1), n, p?.kind ?? p?.propId ?? p?.to ?? p?.trait ?? p?.id ?? '']);
    return emit(n, p); }; } catch {}
  // Canvas 2D dessinés en combat (textures de mots, décalques) : temps cumulé par appel > 2 ms.
  window.__mes.c2d = [];
  try { const g2d = HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext = function (type, ...rest) {
      const c = g2d.call(this, type, ...rest);
      if (type === '2d' && c && !c.__timed) { c.__timed = true;
        for (const m of ['fillText','strokeText','fill','stroke','drawImage','fillRect','arc','ellipse','createRadialGradient','createLinearGradient']) {
          const f = c[m]; if (typeof f !== 'function') continue;
          c[m] = (...a) => { const t0 = performance.now(); const r = f.apply(c, a); const d = performance.now() - t0;
            if (d > 2 && window.__mes.t0) window.__mes.c2d.push([+((t0 - window.__mes.t0) / 1000).toFixed(1), m, +d.toFixed(1)]); return r; };
        } }
      return c;
    }; } catch {}
  // Images de plus de 150 ms : quand (s) et quels scripts (Long Animation Frames).
  window.__mes.pics = [];
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.duration > 150) window.__mes.pics.push({
    t: +((e.startTime - (window.__mes.t0 ?? 0)) / 1000).toFixed(1), ms: Math.round(e.duration),
    scripts: [...(e.scripts ?? [])].sort((a, b) => b.duration - a.duration).slice(0, 3).map((s) => \`\${Math.round(s.duration)}ms \${s.invoker} \${s.sourceFunctionName}@\${(s.sourceURL || '').split('/').pop()}\`) }); })
    .observe({ type: 'long-animation-frame', buffered: false }); } catch {}
})()`;

// Fenêtre réelle (comme poids.mjs) : en headless, la présentation canvas↔compositeur bloque le thread de temps en
// temps (images fantômes de 100-300 ms toutes les ~2 s, hors JS, hors render(), sans lien avec le jeu — mesuré :
// 14 images >100 ms en 30 s headless contre 1 en fenêtré, même match). Le verdict ne mesure que le moteur.
const browser = await chromium.launch({ headless: false, args: LAUNCH_ARGS });
const context = await browser.newContext(GALAXYA55);
const page = await context.newPage();
const console_ = { erreurs: 0, avertissements: 0, exceptionsPage: 0, exemples: [] };
let compter = false;
const note = (k, txt) => { if (!compter) return; console_[k]++; if (console_.exemples.length < 12) console_.exemples.push(`${k}: ${txt.slice(0, 200)}`); };
page.on('console', (m) => { if (m.type() === 'error') note('erreurs', m.text()); else if (m.type() === 'warning') note('avertissements', m.text()); });
page.on('pageerror', (e) => note('exceptionsPage', String(e)));

const server = await serveurPreview();
if (CPU > 1) {
  const cdp = await context.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: CPU });
}
const tGoto = Date.now();
await page.goto(WEAPONS.length ? `${URL}?weapons=${WEAPONS.join(',')}` : URL, { waitUntil: 'load', timeout: 180000 });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 180000 });
await page.evaluate(INSTRUMENT);
const gpuOK = await page.evaluate(() => window.__mes.gpuOK);
if (!gpuOK) console.error('ATTENTION : window.ctx.three.renderer introuvable, compteurs GPU désactivés.');
await page.evaluate(() => {
  window.__bot?.simHuman?.(true, 7);
  window.gameHooks.setSeed(7);
  return import('/src/gameplay/catalogue/persos.ts').then(({ PERSOS }) => window.gameHooks.startMatch({ fighters: [PERSOS[0], { id: 'boss-gary', name: 'Gary', model: 'custom', glbUrl: '/assets/bosses/gary.glb', hpMax: 300, power: 8, agility: 3, trait: 'heavy', catchphrase: '' }], vsAI: true, difficulty: 'medium', map: 'archipel' }));
});
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
const premierCombatMs = Date.now() - tGoto;
// Attendre la fin des compiles de fond du match (2 passes max) : elles portent les mêmes programmes que le rideau
// de chargement compile dans le vrai parcours UI ; les mesurer serait compter du travail de chargement dans le combat.
await page.waitForFunction(() => !(window.__shaderWarmPending > 0), null, { timeout: 30000 }).catch(() => console.error('ATTENTION : préchauffe des shaders encore en cours au début de la mesure.'));

await page.evaluate(() => { window.__mes.frames = []; window.__mes.gpu = []; window.__mes.longtasks = 0;
  window.__mes.evts = []; window.__mes.pics = [];
  window.__mes.t0 = performance.now(); window.__mes.liens = 0; window.__mes.liensT = [];
  window.__mes.progIds = new Set((window.ctx.three?.renderer?.info?.programs ?? []).map((p) => p.id));
  window.__mes.progAvant = (window.ctx.three?.renderer?.info?.programs ?? []).map((p) => ({ name: p.name, key: p.cacheKey })); });
compter = true;
await dort(SECS * 1000);
compter = false;
const mes = await page.evaluate(() => ({ frames: window.__mes.frames.slice(1), gpu: window.__mes.gpu, longtasks: window.__mes.longtasks,
  liens: window.__mes.liens, liensT: window.__mes.liensT, phase: window.ctx.state.phase,
  evts: window.__mes.evts.slice(0, 60), pics: window.__mes.pics, c2d: window.__mes.c2d.slice(0, 60), rendersLents: window.__mes.rendersLents ?? [],
  progNouveaux: (window.ctx.three?.renderer?.info?.programs ?? []).filter((p) => !window.__mes.progIds.has(p.id))
    .map((p) => { const anciens = (window.__mes.progAvant ?? []).filter((a) => a.name === p.name);
      const diff = anciens.length ? (() => { const a = anciens[0].key.split(','), b = p.cacheKey.split(','); return b.filter((v, i) => v !== a[i]).join('|'); })() : 'matériau nouveau';
      return { name: p.name, diff: diff.slice(0, 300) }; }),
  textures: window.ctx.three?.renderer?.info?.memory?.textures ?? null,
  geometries: window.ctx.three?.renderer?.info?.memory?.geometries ?? null,
  pixelRatio: window.ctx.three?.renderer?.getPixelRatio?.() ?? null,
  buffer: (() => { const v = { width: 0, height: 0, set(w, h) { this.width = w; this.height = h; return this; }, floor() { return this; } };
    try { window.ctx.three.renderer.getDrawingBufferSize(v); } catch {} return v; })() }));
await browser.close();
server?.kill();

const tri = mes.frames.filter((d) => d > 0 && d < 5000).sort((a, b) => a - b);
const n1 = Math.max(1, Math.floor(tri.length * 0.01));
const moy = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const p95 = (a) => a.length ? a.slice().sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * 0.95))] : 0;
const gpuF = mes.gpu.filter((g) => g.calls > 0 || g.tris > 0 || g.px > 0);
// Programmes liés plus de 2 s après le début du combat.
const liensApres2s = mes.liensT.filter((t) => t > 2).length;

const r = {
  label: LABEL, url: URL, cpu: CPU, calibration: cal, secs: SECS, phaseFin: mes.phase, images: tri.length,
  fpsMoyen: +(1000 / moy(tri)).toFixed(1),
  fps1pctBas: +(1000 / moy(tri.slice(-n1))).toFixed(1),
  pireImageMs: +tri[tri.length - 1].toFixed(1),
  tachesSup50ms: mes.longtasks,
  premierCombatMs,
  gpu: {
    mesure: gpuOK, imagesComptees: gpuF.length,
    appelsP95: p95(gpuF.map((g) => g.calls)), appelsMax: Math.max(0, ...gpuF.map((g) => g.calls)),
    trianglesP95: p95(gpuF.map((g) => g.tris)), trianglesMax: Math.max(0, ...gpuF.map((g) => g.tris)),
    pixelsP95: p95(gpuF.map((g) => g.px)), pixelsMax: Math.max(0, ...gpuF.map((g) => g.px)),
    liensApres2s, liensT: mes.liensT.slice(0, 30), progNouveaux: mes.progNouveaux,
    evts: mes.evts, pics150ms: mes.pics, c2d: mes.c2d, rendersLents: mes.rendersLents,
    textures: mes.textures, geometries: mes.geometries,
    pixelRatio: mes.pixelRatio, buffer: { w: mes.buffer.width, h: mes.buffer.height },
  },
  console: console_,
};
writeFileSync(join(DIR, `${LABEL}-${Date.now()}.json`), JSON.stringify(r, null, 2));

// Tableau verdict.
const lignes = [
  ['i/s moyen', r.fpsMoyen, `>= ${BUDGET.fpsMoyen}`, r.fpsMoyen >= BUDGET.fpsMoyen],
  ['i/s 1 % bas', r.fps1pctBas, `>= ${BUDGET.fps1pctBas}`, r.fps1pctBas >= BUDGET.fps1pctBas],
  ['pire image', `${r.pireImageMs} ms`, `<= ${BUDGET.pireImageMs} ms`, r.pireImageMs <= BUDGET.pireImageMs],
  ['taches > 50 ms', r.tachesSup50ms, `<= ${BUDGET.tachesSup50ms}`, r.tachesSup50ms <= BUDGET.tachesSup50ms],
  ['1er combat', `${premierCombatMs} ms`, `<= ${BUDGET.premierCombatMs} ms`, premierCombatMs <= BUDGET.premierCombatMs],
  ['appels dessin p95', r.gpu.appelsP95, `<= ${BUDGET.appelsP95}`, gpuOK && r.gpu.appelsP95 <= BUDGET.appelsP95],
  ['triangles p95', r.gpu.trianglesP95, `<= ${BUDGET.trianglesP95}`, gpuOK && r.gpu.trianglesP95 <= BUDGET.trianglesP95],
  ['pixels p95', `${(r.gpu.pixelsP95 / 1e6).toFixed(2)} Mpx`, `<= ${(BUDGET.pixelsP95 / 1e6).toFixed(2)} Mpx`, gpuOK && r.gpu.pixelsP95 <= BUDGET.pixelsP95],
  ['shaders liés après 2 s', liensApres2s, `= 0`, gpuOK && liensApres2s === 0],
  ['erreurs console', console_.erreurs + console_.exceptionsPage, `= 0`, console_.erreurs + console_.exceptionsPage === 0],
];
console.log('\n┌─────────────────────────┬──────────────┬──────────────┬────────┐');
for (const [m, v, b, ok] of lignes) console.log(`│ ${m.padEnd(23)} │ ${String(v).padEnd(12)} │ ${String(b).padEnd(12)} │ ${ok ? 'OK    ' : 'ÉCHEC '} │`);
console.log('└─────────────────────────┴──────────────┴──────────────┴────────┘');
console.log(`GPU : buffer ${mes.buffer.width}x${mes.buffer.height} (ratio ${mes.pixelRatio}), textures ${mes.textures}, géométries ${mes.geometries}, max : ${r.gpu.appelsMax} appels / ${r.gpu.trianglesMax} tris / ${(r.gpu.pixelsMax / 1e6).toFixed(2)} Mpx`);
const echecs = lignes.filter((l) => !l[3]).length;
console.log(echecs === 0 ? 'VERDICT : PASSE' : `VERDICT : ÉCHEC (${echecs} critères)`);
process.exit(echecs === 0 ? 0 : 1);
