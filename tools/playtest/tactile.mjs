// Preuve des commandes tactiles (src/ui/touch/) : en Pixel 7 émulé, un match contre le bot Facile piloté
// UNIQUEMENT par des touchers CDP (`Input.dispatchTouchEvent`, plusieurs doigts), jamais par gameHooks.input.
// Prouve : déplacement selon la direction du joystick, tir chargé puis relâché, saut et double saut, parade
// pendant la fenêtre, changement d'arme, déplacement + tir à deux doigts. Puis, sur PC sans tactile : pas de
// commandes à l'écran, aide clavier présente, clavier inchangé.
// Usage : node tools/playtest/tactile.mjs [url]   (défaut http://localhost:5186/)
// Sortie : reports/playtest/tactile/ (resume.json, captures). Code de sortie 1 si une preuve échoue.
import { chromium } from 'playwright';
import { ouvrirPage, capture, ecrireResume, attendreJeu, dort, PIXEL7 } from './lib.mjs';

const URL = process.argv[2] || 'http://localhost:5186/';
const resume = { url: URL, preuves: {}, erreurs: [] };
const ok = (nom, reussi, detail) => { resume.preuves[nom] = { ok: !!reussi, ...detail }; console.log(`${reussi ? 'OK  ' : 'ÉCHEC'} ${nom} ${JSON.stringify(detail)}`); };

const { browser, context, page, dir } = await ouvrirPage('tactile', URL);
const cdp = await context.newCDPSession(page);

// ---------- Doigts : état des points actifs, chaque envoi décrit tous les doigts posés ----------
const doigts = new Map();
const point = (id, p) => ({ x: p.x, y: p.y, id, radiusX: 8, radiusY: 8, force: 1 });
async function envoyer(type) {
  await cdp.send('Input.dispatchTouchEvent', { type, touchPoints: [...doigts.entries()].map(([id, p]) => point(id, p)) });
}
async function poser(id, x, y) { doigts.set(id, { x, y }); await envoyer('touchStart'); }
async function glisser(id, x, y) { doigts.set(id, { x, y }); await envoyer('touchMove'); }
async function lever(id) {
  // Mesuré : Chrome ne relâche pas un doigt simplement absent d'un touchMove ; touchEnd qui ne liste QUE ce doigt
  // le relâche seul, les autres restent posés.
  const p = doigts.get(id);
  doigts.delete(id);
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [point(id, p)] });
}
async function glisserProgressif(id, x, y, pas = 5) {
  const p = doigts.get(id);
  for (let i = 1; i <= pas; i++) await glisser(id, p.x + ((x - p.x) * i) / pas, p.y + ((y - p.y) * i) / pas);
}

const P1 = () => page.evaluate(() => { const p = window.ctx.state.players[0]; return { pos: [...p.pos], charge: p.charge ?? 0, selected: p.selected, cd: [...(p.cooldowns ?? [])], blocking: !!p.blocking, pct: p.pct }; });
const centre = (sel) => page.evaluate((sel) => { const r = document.querySelector(sel)?.getBoundingClientRect(); return r && r.width ? { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width } : null; }, sel);
const evts = () => page.evaluate(() => window.__evts.splice(0));
const sansY = (a, b) => [b[0] - a[0], b[2] - a[2]];
const dot = (u, v) => u[0] * v[0] + u[1] * v[1];
const long = (u) => Math.hypot(u[0], u[1]);

try {
  await attendreJeu(page);
  // Journal des événements du bus utiles à la preuve (lecture seule).
  await page.evaluate(() => {
    window.__evts = [];
    const bus = window.ctx.bus;
    for (const n of ['move:jump', 'fire', 'projectile:spawn', 'weapon:pick', 'parry:result', 'projectile:incoming', 'block', 'hit']) {
      bus.on(n, (p) => window.__evts.push({ n, t: performance.now(), p: { player: p.player, target: p.target, owner: p.owner, grade: p.grade, deltaMs: p.deltaMs, etaMs: p.etaMs, index: p.index, on: p.on } }));
    }
    window.__incoming = null;
    bus.on('projectile:incoming', ({ target, etaMs }) => { if (target === 0) window.__incoming = { impactAt: performance.now() + etaMs, etaMs }; });
    // Garde-fou de la preuve : aucun appel à gameHooks.input pendant tout le test.
    window.__hookInputs = 0;
    const orig = window.gameHooks.input;
    window.gameHooks.input = (...a) => { if (a[0] === 0) window.__hookInputs++; return orig(...a); };
  });
  await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', seed: 42 }));
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
  await dort(600);
  const depart = (await P1()).pos;

  // Mise en place (pas une commande) : entre deux preuves, P1 revient à son point de départ, debout et libre,
  // pour qu'un coup du bot ou un bord d'arène ne fausse pas la mesure suivante.
  async function pret() {
    // Match fini entre deux preuves (P1 éjecté deux fois) : on relance un match, toujours contre le bot Facile.
    const st = await page.evaluate(() => ({ phase: window.ctx.state.phase, winner: window.ctx.state.winner, rt: window.__lsmash.runtime(0) }));
    if (st.winner != null || st.phase === 'end' || st.phase === 'ko') {
      resume.matchsRelances = (resume.matchsRelances ?? 0) + 1;
      await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', seed: 43 }));
      await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
    }
    await page.waitForFunction(() => { const r = window.__lsmash.runtime(0); return window.ctx.state.phase === 'fight' && !r.launch && !r.ledge && !r.dead; }, null, { timeout: 15000 })
      .catch(async (e) => { throw new Error(`P1 pas prêt : ${JSON.stringify(await page.evaluate(() => ({ phase: window.ctx.state.phase, winner: window.ctx.state.winner, stocks: window.ctx.state.players.map((p) => p.stocks), rt: window.__lsmash.runtime(0) })))} (${e.message.slice(0, 60)})`); });
    await page.evaluate(([x, y, z]) => window.__lsmash.place(0, x, y, z), depart);
    await page.waitForFunction(() => window.__lsmash.runtime(0).grounded, null, { timeout: 5000 }).catch(() => {});
    await dort(150);
  }
  // Une preuve se rejoue jusqu'à 4 fois : le bot peut toucher P1 pendant la mesure (il ne peut alors plus agir).
  async function essayer(nom, fn, n = 4) {
    const essais = [];
    let reussi = false;
    for (let k = 0; k < n && !reussi; k++) {
      await pret();
      await evts();
      const pct = (await P1()).pct;
      const r = await fn(k);
      reussi = r.reussi;
      essais.push({ ...r.detail, toucheParLeBot: (await P1()).pct > pct });
    }
    ok(nom, reussi, { essais });
  }
  const wrap = (fn) => fn;

  const visibles = await page.evaluate(() => ({
    couche: !!document.querySelector('.touch-layer:not([hidden])'),
    aideClavier: [...document.querySelectorAll('.ctrl')].some((e) => e.offsetParent !== null),
    tailles: ['.touch-fire', '.touch-jump', '.touch-parry'].map((s) => Math.round(document.querySelector(s)?.getBoundingClientRect().width ?? 0)),
  }));
  ok('affichage', visibles.couche && !visibles.aideClavier && visibles.tailles.every((t) => t >= 48), visibles);
  await capture(page, dir, '01-combat-tactile');

  const H = PIXEL7.viewport.height, W = PIXEL7.viewport.width;
  const base = { x: W * 0.2, y: H * 0.55 };
  const fire = await centre('.touch-fire');
  const jump = await centre('.touch-jump');
  const parry = await centre('.touch-parry');
  // Repère de la vue de P1 au moment de la mesure : avant = regard de sa caméra, droite = (-avant.z, avant.x).
  const repere = () => page.evaluate(() => {
    const c = window.ctx.three.cameras?.[0] ?? window.ctx.three.camera;
    const v = c.getWorldDirection(c.position.clone());
    const l = Math.hypot(v.x, v.z);
    return { avant: [v.x / l, v.z / l], droite: [-v.z / l, v.x / l] };
  });
  const cos = (u, v) => dot(u, v) / (long(u) * long(v) || 1);
  const pretATirer = () => page.waitForFunction(() => { const p = window.ctx.state.players[0]; return (p.cooldowns?.[p.selected] ?? 0) <= 0; }, null, { timeout: 15000 });

  // ---------- 1. Déplacement : chaque direction du joystick, comparée à la direction attendue dans la vue ----------
  for (const [nom, dx, dy] of [['droite', 1, 0], ['gauche', -1, 0], ['avant', 0, -1], ['arriere', 0, 1], ['diagonale', 0.7071, -0.7071]]) {
    await essayer(`deplacement-${nom}`, wrap(async () => {
      const rep = await repere();
      const attendu = [rep.droite[0] * dx + rep.avant[0] * -dy, rep.droite[1] * dx + rep.avant[1] * -dy];
      const a = (await P1()).pos;
      await poser(1, base.x, base.y);
      await glisserProgressif(1, base.x + dx * 70, base.y + dy * 70);
      await dort(350);
      if (nom === 'droite') await capture(page, dir, '02-joystick-droite');
      const b = (await P1()).pos;
      await lever(1);
      const dep = sansY(a, b);
      return { reussi: long(dep) > 0.5 && cos(dep, attendu) > 0.8, detail: { distance: +long(dep).toFixed(2), cosAttendu: +cos(dep, attendu).toFixed(2) } };
    }));
  }
  // Zone morte : un glissement de 6 px ne bouge pas P1.
  await essayer('zone-morte', wrap(async () => {
    const a = (await P1()).pos;
    await poser(1, base.x, base.y); await glisser(1, base.x + 6, base.y); await dort(300);
    const b = (await P1()).pos;
    await lever(1);
    return { reussi: long(sansY(a, b)) < 0.05, detail: { distance: +long(sansY(a, b)).toFixed(3) } };
  }));

  // ---------- 2. Tir chargé puis relâché ----------
  await essayer('tir-charge', wrap(async () => {
    await pretATirer();
    await poser(2, fire.x, fire.y);
    await dort(700);
    const pendant = await P1();
    const enAppui = await page.evaluate(() => document.querySelector('.touch-fire').classList.contains('down'));
    await capture(page, dir, '03-tir-en-charge');
    const avant = (await evts()).filter((e) => e.n === 'fire' && e.p.player === 0).length;
    await lever(2);
    await dort(200);
    const apres = (await evts()).filter((e) => e.n === 'fire' && e.p.player === 0).length;
    return { reussi: pendant.charge > 0.2 && avant === 0 && apres > 0, detail: { boutonEnfonce: enAppui, chargePendantAppui: +pendant.charge.toFixed(2), tirsAvantRelache: avant, tirsApresRelache: apres } };
  }));

  // ---------- 3. Saut et double saut ----------
  await essayer('saut-double-saut', wrap(async () => {
    const y0 = (await P1()).pos[1];
    await poser(3, jump.x, jump.y); await dort(50); await lever(3);
    await dort(200);
    const y1 = (await P1()).pos[1];
    await poser(3, jump.x, jump.y); await dort(50); await lever(3);
    await dort(200);
    const y2 = (await P1()).pos[1];
    await capture(page, dir, '04-double-saut');
    const sauts = (await evts()).filter((e) => e.n === 'move:jump' && e.p.player === 0).length;
    await dort(900);
    return { reussi: sauts === 2 && y1 > y0 + 0.3 && y2 > y1, detail: { sautsEmis: sauts, hauteurs: [y0, y1, y2].map((v) => +v.toFixed(2)) } };
  }));

  // ---------- 4. Changement d'arme (cartes du HUD) ----------
  await essayer('changement-arme', wrap(async () => {
    const cartes = await page.evaluate(() => [...document.querySelectorAll('.half.p1 .wcard')].map((c) => { const r = c.getBoundingClientRect(); return r.width ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : null; }));
    const choix = [];
    for (const i of [1, 2, 0]) {
      if (!cartes[i]) continue;
      await poser(4, cartes[i].x, cartes[i].y); await dort(50); await lever(4);
      await dort(100);
      choix.push({ touchee: i, selectionnee: (await P1()).selected });
      if (i === 2) await capture(page, dir, '05-arme-3');
    }
    const picks = (await evts()).filter((e) => e.n === 'weapon:pick' && e.p.player === 0).map((e) => e.p.index);
    return { reussi: choix.length === 3 && choix.every((c) => c.touchee === c.selectionnee), detail: { choix, weaponPick: picks } };
  }));

  // ---------- 5. Déplacement + tir à deux doigts ----------
  await essayer('deux-doigts', wrap(async () => {
    await pretATirer();
    const p0 = (await P1()).pos;
    await poser(5, base.x, base.y);
    await glisserProgressif(5, base.x + 70, base.y);
    await poser(6, fire.x, fire.y);
    await dort(500);
    const mi = await P1();
    await capture(page, dir, '06-deux-doigts');
    await lever(6);
    await dort(250);
    const p1 = (await P1()).pos;
    await lever(5);
    const tirs = (await evts()).filter((e) => e.n === 'fire' && e.p.player === 0).length;
    const d1 = long(sansY(p0, mi.pos)), d2 = long(sansY(mi.pos, p1));
    return { reussi: d1 > 0.3 && d2 > 0.1 && mi.charge > 0.1 && tirs > 0, detail: { deplacementPendantCharge: +d1.toFixed(2), chargeAuMilieu: +mi.charge.toFixed(2), deplacementApresTir: +d2.toFixed(2), tirs } };
  }));

  // ---------- 6. Parade : toucher BLOCK pendant la fenêtre d'un tir entrant ----------
  await pret();
  const essais = [];
  let reussie = null;
  let avance = 40;
  const t0 = Date.now();
  await page.evaluate(() => (window.__incoming = null));
  while (Date.now() - t0 < (reussie ? 45000 : 90000)) {
    const inc = await page.evaluate(() => { const i = window.__incoming; if (!i) return null; window.__incoming = null; return { reste: i.impactAt - performance.now(), etaMs: i.etaMs }; });
    if (!inc) { await dort(15); continue; }
    // Appui `avance` ms avant l'impact prévu, corrigé d'un essai à l'autre comme un joueur qui apprend : sous
    // émulation, l'image est lente et le temps de jeu en retard sur l'horloge, l'impact réel arrive plus tard.
    const attente = inc.reste - avance;
    if (attente < 0) { essais.push({ etaMs: Math.round(inc.etaMs), tropTard: true, resultats: [] }); continue; }
    await evts();
    await dort(attente);
    const alerte = await page.evaluate(() => document.querySelector('.touch-parry')?.classList.contains('alert'));
    await poser(7, parry.x, parry.y);
    if (!essais.length) await capture(page, dir, '07-parade-fenetre');
    await dort(450);
    await lever(7);
    await dort(150);
    const res = (await evts()).filter((e) => e.n === 'parry:result' && e.p.player === 0);
    const essai = { etaMs: Math.round(inc.etaMs), avanceMs: Math.round(avance), boutonEnAlerte: alerte, resultats: res.map((e) => `${e.p.grade} (${e.p.deltaMs} ms)`) };
    const delta = res.find((e) => e.p.grade === 'good')?.p.deltaMs;
    if (delta != null) avance = Math.max(-300, Math.min(200, avance - (delta - 70)));
    essais.push(essai);
    if (res.some((e) => e.p.grade === 'perfect' || e.p.grade === 'good') && alerte) reussie = reussie ?? essai;
    // Une parade réussie suffit ; on continue jusqu'à une PARFAITE, au plus 8 essais.
    if (res.some((e) => e.p.grade === 'perfect') && alerte) break;
    if (reussie && essais.length >= 8) break;
    if (essais.length % 2 === 0) await pret();
  }
  await capture(page, dir, '08-apres-parade');
  ok('parade', !!reussie, { essais, parfaite: essais.some((e) => e.resultats.some((r) => r.startsWith('perfect'))) });

  const hookInputs = await page.evaluate(() => window.__hookInputs);
  ok('sans-gameHooks-input', hookInputs === 0, { appelsP1: hookInputs });
} catch (e) {
  resume.erreurs.push(String(e).slice(0, 500));
  console.log('ERREUR', e);
} finally {
  await browser.close();
}

// ---------- PC sans tactile : rien n'a changé au clavier ----------
try {
  const b = await chromium.launch({ headless: true, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
  const pg = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  await pg.goto(URL, { waitUntil: 'load', timeout: 120000 });
  await attendreJeu(pg);
  await pg.evaluate(() => {
    window.__tirs = 0;
    window.ctx.bus.on('projectile:spawn', ({ owner }) => { if (owner === 0) window.__tirs++; });
    window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', seed: 42 });
  });
  await pg.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
  await dort(600);
  const pos = () => pg.evaluate(() => [...window.ctx.state.players[0].pos]);
  const a = await pos();
  await pg.keyboard.down('KeyD'); await dort(500); await pg.keyboard.up('KeyD');
  const bpos = await pos();
  await pg.keyboard.down('KeyF'); await dort(400); await pg.keyboard.up('KeyF');
  await dort(300);
  const pc = await pg.evaluate(() => ({
    couche: !!document.querySelector('.touch-layer'),
    aideClavier: [...document.querySelectorAll('.ctrl')].some((e) => e.offsetParent !== null),
    tirs: window.__tirs,
  }));
  await pg.screenshot({ path: `${dir}/09-pc-clavier.png` });
  ok('pc-clavier', !pc.couche && pc.aideClavier && long(sansY(a, bpos)) > 0.5 && pc.tirs > 0, { ...pc, deplacementD: +long(sansY(a, bpos)).toFixed(2) });
  await b.close();
} catch (e) {
  resume.erreurs.push(`pc : ${String(e).slice(0, 400)}`);
  console.log('ERREUR PC', e);
}

ecrireResume(dir, resume);
const echecs = Object.entries(resume.preuves).filter(([, v]) => !v.ok).map(([k]) => k);
console.log(`\n${Object.keys(resume.preuves).length - echecs.length}/${Object.keys(resume.preuves).length} preuves · captures : ${dir}`);
if (echecs.length || resume.erreurs.length) { console.log('Échecs :', echecs.join(', '), resume.erreurs.join(' | ')); process.exit(1); }
