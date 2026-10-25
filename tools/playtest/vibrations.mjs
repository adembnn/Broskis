// Preuve du lot vibrations (R12, Retours) : espionne navigator.vibrate et vérifie motifs, plafond, réglage
// coupé, PC non tactile et navigateur sans vibrate. Usage : node tools/playtest/vibrations.mjs [url]
// (serveur Vite déjà lancé, par défaut http://localhost:5188/). Sort en erreur si un contrôle échoue.
import { chromium } from 'playwright';
import { PIXEL7, axeDir, ecrireResume, dort } from './lib.mjs';

const URL = process.argv[2] || 'http://localhost:5188/';
const dir = axeDir('vibrations');
const ARGS = ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'];
const PC = { viewport: { width: 1280, height: 720 }, isMobile: false, hasTouch: false, deviceScaleFactor: 1 };

// Espion posé avant le jeu : chaque appel est noté (motif, instant).
const ESPION = () => {
  window.__vib = [];
  const orig = navigator.vibrate?.bind(navigator);
  if (orig) navigator.vibrate = (m) => { window.__vib.push({ m: Array.isArray(m) ? [...m] : [m], t: performance.now() }); return true; };
};
const SANS_VIBRATE = () => {
  window.__vib = [];
  try { Object.defineProperty(Navigator.prototype, 'vibrate', { value: undefined, configurable: true }); } catch { /* rien */ }
};

// Dans la page, en une seule tâche synchrone (aucun événement du vrai combat ne peut s'intercaler) :
// on laisse passer 450 ms (plafond et motif prioritaire en cours écoulés), on vide l'espion, on émet, on relit.
const EMETTRE = (evenements) => {
  const t0 = performance.now();
  while (performance.now() - t0 < 450) { /* attente active */ }
  window.__vib.length = 0;
  for (const [nom, data] of evenements) window.ctx.bus.emit(nom, data);
  return window.__vib.map((v) => v.m);
};

const P = [0, 1, 0];
const hit = (target, attacker) => ['hit', { target, attacker, weapon: { id: 'test' }, damage: 5, knockback: P, crit: false, pos: P }];
const stock = (player) => ['stock:lost', { player, stocksLeft: 1, exitPos: P, side: 'side' }];

const resultats = [];
const verifier = (nom, ok, detail) => { resultats.push({ nom, ok, detail }); console.log(`${ok ? 'OK ' : 'ÉCHEC'} ${nom} · ${JSON.stringify(detail)}`); };
const egal = (a, b) => JSON.stringify(a) === JSON.stringify(b);

async function ouvrir(browser, contexte, init) {
  const context = await browser.newContext(contexte);
  await context.addInitScript(init);
  const page = await context.newPage();
  page.on('pageerror', (e) => console.log(`  pageerror ${String(e).slice(0, 200)}`));
  await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx?.state && window.__haptics, null, { timeout: 120000 });
  await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'archipel' }));
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
  return { context, page };
}

const browser = await chromium.launch({ args: ARGS });
try {
  // 1. Pixel 7 : motifs, plafond, réglage.
  const { context, page } = await ouvrir(browser, PIXEL7, ESPION);
  const M = await page.evaluate(() => window.__haptics.motifs);
  verifier('réglage activé par défaut', await page.evaluate(() => window.__haptics.getVibration()), {});
  const cas = [
    ['impact reçu', [hit(0, 1)], [M.impactRecu]],
    ['impact donné', [hit(1, 0)], [M.impactDonne]],
    ['impact entre bots (P1 absent) : rien', [hit(1, 1)], []],
    ['tir entrant sur P1', [['projectile:incoming', { id: 'x', target: 0, etaMs: 400 }]], [M.tirEntrant]],
    ['PERFECT', [['parry:result', { player: 0, grade: 'perfect', deltaMs: 10 }]], [M.parfait]],
    ['parade good : rien', [['parry:result', { player: 0, grade: 'good', deltaMs: 90 }]], []],
    ['PERFECT du bot : rien', [['parry:result', { player: 1, grade: 'perfect', deltaMs: 10 }]], []],
    ['K.O. donné', [stock(1)], [M.koDonne]],
    ['K.O. reçu', [stock(0)], [M.koRecu]],
    ['K.O. final juste après la perte de vie : un seul motif', [stock(1), ['ko', { player: 1, cause: 'ringout' }]], []],
    ['BRO SMASH', [['super:fire', { player: 0 }]], [M.broSmash]],
    ['BRO SMASH du bot : rien', [['super:fire', { player: 1 }]], []],
    ['victoire', [['match:end', { winner: 0 }]], [M.victoire]],
    ['défaite', [['match:end', { winner: 1 }]], [M.defaite]],
    // Plafond : 5 impacts dans la même milliseconde = 1 vibration ; un motif prioritaire passe quand même.
    ['plafond : 5 impacts = 1 vibration', [hit(0, 1), hit(0, 1), hit(1, 0), hit(0, 1), hit(1, 0)], [M.impactRecu]],
    ['plafond : PERFECT passe juste après un impact', [hit(0, 1), ['parry:result', { player: 0, grade: 'perfect', deltaMs: 5 }]], [M.impactRecu, M.parfait]],
    ['un impact ne coupe pas un PERFECT en cours', [['parry:result', { player: 0, grade: 'perfect', deltaMs: 5 }], hit(0, 1)], [M.parfait]],
  ];
  // Le cas « K.O. final » suit un « K.O. reçu » de P1 : on attend 1 s pour que la perte de vie de P2 compte.
  for (const [nom, evts, attendu] of cas) {
    if (nom.startsWith('K.O. final')) {
      await dort(1100);
      const r = await page.evaluate(EMETTRE, evts);
      verifier(nom, egal(r, [M.koDonne]), { recu: r });
      continue;
    }
    const r = await page.evaluate(EMETTRE, evts);
    verifier(nom, egal(r, attendu), { recu: r, attendu });
  }
  await dort(1100);
  // Plafond dans le temps : impacts toutes les 20 ms pendant 300 ms, au moins 50 ms entre deux appels.
  const espaces = await page.evaluate(async () => {
    window.__vib.length = 0;
    const t0 = performance.now();
    while (performance.now() - t0 < 300) {
      window.ctx.bus.emit('hit', { target: 0, attacker: 1, weapon: { id: 'test' }, damage: 1, knockback: [0, 0, 0], crit: false, pos: [0, 0, 0] });
      await new Promise((r) => setTimeout(r, 20));
    }
    const t = window.__vib.map((v) => v.t);
    return { n: t.length, ecarts: t.slice(1).map((x, i) => Math.round(x - t[i])) };
  });
  verifier('plafond dans le temps : écart ≥ 50 ms', espaces.n >= 2 && espaces.ecarts.every((e) => e >= 49), espaces);

  // Réglage coupé : persistant après rechargement, zéro appel.
  await page.evaluate(() => window.__haptics.setVibration(false));
  await page.reload({ waitUntil: 'load' });
  await page.waitForFunction(() => window.__haptics && window.ctx?.state, null, { timeout: 120000 });
  const stocke = await page.evaluate(() => [localStorage.getItem('broskis.vibration'), window.__haptics.getVibration()]);
  verifier('réglage coupé persistant', egal(stocke, ['0', false]), { stocke });
  const coupe = await page.evaluate(EMETTRE, [hit(0, 1), ['parry:result', { player: 0, grade: 'perfect', deltaMs: 5 }], stock(0), ['super:fire', { player: 0 }], ['match:end', { winner: 0 }]]);
  verifier('réglage coupé : zéro appel', coupe.length === 0, { recu: coupe });
  await page.evaluate(() => window.__haptics.setVibration(true));
  const remis = await page.evaluate(EMETTRE, [hit(0, 1)]);
  verifier('réglage remis : vibre de nouveau', egal(remis, [M.impactRecu]), { recu: remis });

  // Vrai combat : 8 s de tirs de P1 par gameHooks.input, pour voir passer de vraies vibrations.
  await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'archipel' }));
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
  await page.evaluate(() => { window.__vib.length = 0; });
  for (let i = 0; i < 10; i++) {
    await page.evaluate(() => window.gameHooks.input(0, 'fire', true));
    await dort(450);
    await page.evaluate(() => window.gameHooks.input(0, 'fire', false));
    await dort(350);
  }
  const reel = await page.evaluate(() => window.__vib.map((v) => v.m));
  console.log(`info combat réel (8 s, P1 tire) : ${reel.length} vibrations ${JSON.stringify(reel.slice(0, 8))}`);
  await context.close();

  // 2. PC non tactile : zéro appel.
  const pc = await ouvrir(browser, PC, ESPION);
  const rPc = await pc.page.evaluate(EMETTRE, [hit(0, 1), ['parry:result', { player: 0, grade: 'perfect', deltaMs: 5 }], stock(1), ['match:end', { winner: 0 }]]);
  verifier('PC non tactile : zéro appel', rPc.length === 0, { recu: rPc });
  await pc.context.close();

  // 3. Téléphone sans navigator.vibrate : aucun appel, aucune erreur.
  const sv = await ouvrir(browser, PIXEL7, SANS_VIBRATE);
  const erreurs = [];
  sv.page.on('pageerror', (e) => erreurs.push(String(e)));
  const rSv = await sv.page.evaluate((e) => { const r = window.__haptics.jouer('parfait'); for (const [n, d] of e) window.ctx.bus.emit(n, d); return r; }, [hit(0, 1), stock(0)]);
  await dort(200);
  verifier('sans navigator.vibrate : rien, sans erreur', rSv === false && erreurs.length === 0, { jouer: rSv, erreurs });
  await sv.context.close();
} finally {
  await browser.close();
}

const echecs = resultats.filter((r) => !r.ok);
ecrireResume(dir, { url: URL, total: resultats.length, echecs: echecs.length, resultats });
console.log(`\n${resultats.length - echecs.length}/${resultats.length} contrôles verts`);
process.exit(echecs.length ? 1 : 0);
