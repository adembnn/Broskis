// Preuve du lot « sans IA » : Pixel 7 paysage émulé, build de production servi par `vite preview`.
// Parcours écran titre → perso → arsenal → présentation → arène → combat → fin → Rematch → fin → Menu, au doigt
// uniquement (locator.tap). Compte les requêtes /api/* et les appels à getUserMedia (attendus : 0), relève les
// textes visibles qui parlent d'IA, de photo ou de voix (attendu : aucun), et vérifie qu'en match complet contre le
// bot Medium sa posture change au moins une fois. Captures et resume.json dans reports/playtest/sans-ia/.
// Usage : npm run build && npx vite preview --port 5187 --strictPort, puis node tools/playtest/sans-ia.mjs [url]
import { ouvrirPage, capture, ecrireResume, attendreJeu, dort } from './lib.mjs';

const URL_JEU = process.argv[2] || 'http://localhost:5187/';
const AXE = 'sans-ia';
const MOTS = /\bAI\b|gemini|scan|snap|photo|camera|voice/i;

const { browser, context, page, dir } = await ouvrirPage(AXE, 'about:blank');
const apiRequetes = [];
page.on('request', (r) => { if (new URL(r.url()).pathname.startsWith('/api/')) apiRequetes.push(r.url()); });
await context.addInitScript(() => {
  window.__gum = 0;
  const md = navigator.mediaDevices;
  if (md) {
    for (const k of ['getUserMedia', 'getDisplayMedia']) {
      const orig = md[k]?.bind(md);
      md[k] = (...a) => { window.__gum += 1; return orig ? orig(...a) : Promise.reject(new Error('blocked')); };
    }
  }
  const legacy = navigator.getUserMedia;
  if (legacy) navigator.getUserMedia = (...a) => { window.__gum += 1; return legacy.apply(navigator, a); };
});

const resume = { url: URL_JEU, ecrans: [], textesInterdits: [], hautsDePage: [], echecs: [] };
const echec = (m) => { resume.echecs.push(m); console.log('ECHEC', m); };

/** Textes visibles (feuilles du DOM affichées) contenant un mot interdit. */
async function textesInterdits(ecran) {
  const trouves = await page.evaluate((src) => {
    const re = new RegExp(src.source, src.flags);
    const out = new Set();
    const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      const t = n.textContent.trim();
      if (!t || !re.test(t)) continue;
      const elx = n.parentElement;
      if (!elx || elx.closest('script,style')) continue;
      const r = elx.getBoundingClientRect();
      const cs = getComputedStyle(elx);
      if (r.width === 0 || r.height === 0 || cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
      if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
      out.add(t.slice(0, 120));
    }
    return [...out];
  }, { source: MOTS.source, flags: MOTS.flags });
  for (const t of trouves) resume.textesInterdits.push({ ecran, texte: t });
}

/** Le bouton est entièrement visible dans la fenêtre (915×412) et pas recouvert. */
async function visible(loc, nom) {
  await loc.waitFor({ state: 'visible', timeout: 20000 });
  const box = await loc.boundingBox();
  const vp = page.viewportSize();
  const ok = !!box && box.y >= 0 && box.x >= 0 && box.y + box.height <= vp.height + 0.5 && box.x + box.width <= vp.width + 0.5;
  const dessus = ok && await loc.evaluate((e) => {
    const r = e.getBoundingClientRect();
    const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return !!top && (top === e || e.contains(top));
  });
  resume.hautsDePage.push({ nom, box, dansEcran: ok, nonRecouvert: dessus });
  if (!ok) echec(`${nom} : hors de l'écran (${JSON.stringify(box)})`);
  else if (!dessus) echec(`${nom} : recouvert par un autre élément`);
}

async function ecran(nom) {
  await dort(400);
  const p = await capture(page, dir, nom);
  resume.ecrans.push(p);
  await textesInterdits(nom);
  console.log('capture', p);
}

const phase = () => page.evaluate(() => window.gameState?.phase ?? window.ctx?.state?.phase);
async function attendrePhase(ph, timeout = 60000) {
  await page.waitForFunction((x) => (window.gameState?.phase ?? window.ctx?.state?.phase) === x, ph, { timeout, polling: 250 });
}

try {
  await page.goto(URL_JEU, { waitUntil: 'load', timeout: 120000 });
  await attendreJeu(page);

  // 1. Écran titre
  const play = page.locator('.title-play');
  await visible(play, 'PLAY');
  await dort(1200);
  await ecran('01-titre');
  resume.titre = await page.evaluate(() => ({
    accroche: document.querySelector('.title-tagline')?.textContent,
    boutons: [...document.querySelectorAll('.title-card button:not([hidden])')].filter((b) => b.offsetParent).map((b) => b.textContent.trim()),
  }));
  await play.tap();

  // 2. Choix du perso
  const ready = page.locator('.ready-bar');
  await visible(ready, 'Ready to fight!');
  if (await ready.isDisabled()) echec('Ready to fight! désactivé alors qu\'un perso est présélectionné');
  if (!(await page.locator('.fighter-tile.picked').count())) echec('aucune tuile de perso montrée comme choisie');
  await ecran('02-perso-defaut');
  await page.locator('.fighter-tile').nth(1).tap();
  await dort(200);
  resume.persoChoisi = await page.locator('.fighter-tile.picked .fighter-tile-name').textContent();
  if (resume.persoChoisi?.trim() !== (await page.locator('.fighter-tile').nth(1).locator('.fighter-tile-name').textContent())?.trim()) echec('la tuile touchée ne passe pas à l\'état choisi');
  await ecran('03-perso-choisi');
  await visible(ready, 'Ready to fight! (après choix)');
  await ready.tap();

  // 3. Arsenal
  const pret = page.locator('.arsenal-card .screen-foot .b-btn.cta');
  await visible(pret, 'Ready! (arsenal)');
  if (await pret.isDisabled()) echec('Ready! de l\'arsenal désactivé malgré les armes par défaut');
  await ecran('04-arsenal');
  await page.locator('.arsenal-slot').nth(1).tap();
  await page.locator('.rack-tile').last().tap();
  await dort(200);
  await ecran('05-arsenal-modifie');
  await visible(pret, 'Ready! (arsenal, après choix)');
  await pret.tap();

  // 4. Présentation des armes
  const skip = page.locator('.reveal-footer .b-btn.alt');
  await visible(skip, 'Skip presentation');
  await ecran('06-presentation');
  await skip.tap();

  // 5. Arène
  const tuileMap = page.locator('.map-tile').first();
  await visible(tuileMap, 'tuile d\'arène');
  await ecran('07-arene');
  await tuileMap.tap();

  // 6. Combat complet contre le bot Medium, joué côté P1 par l'humain simulé du dépôt
  await attendrePhase('fight', 90000);
  resume.difficulte = await page.evaluate(() => window.gameState?.difficulty);
  await dort(1500);
  await ecran('08-combat');
  await page.evaluate(() => window.__bot?.simHuman(true, 7));
  const postures = [];
  const t0 = Date.now();
  let capt = false;
  while (Date.now() - t0 < 260000) {
    const info = await page.evaluate(() => ({ ph: window.gameState?.phase, st: window.__bot?.info().stance, src: window.__bot?.info().gemini.lastSource, t: window.gameState?.timerLeft }));
    if (info.st && postures[postures.length - 1]?.posture !== info.st) postures.push({ posture: info.st, source: info.src, s: Math.round((Date.now() - t0) / 1000) });
    if (!capt && Date.now() - t0 > 20000) { await ecran('09-combat-milieu'); capt = true; }
    if (info.ph !== 'fight' && info.ph !== 'countdown') break;
    await dort(500);
  }
  await page.evaluate(() => window.__bot?.simHuman(false));
  resume.postures = postures;
  resume.changementsDePosture = Math.max(0, postures.length - 1);
  resume.dureeMatchS = Math.round((Date.now() - t0) / 1000);
  if (resume.changementsDePosture < 1) echec('la posture du bot n\'a jamais changé');

  // 7. Fin de match : Rematch et Menu visibles
  const rematch = page.locator('.end-actions .b-btn.cta');
  const menu = page.locator('.end-actions .b-btn:not(.cta)').first();
  await rematch.waitFor({ state: 'visible', timeout: 30000 });
  resume.gagnant1 = await page.evaluate(() => window.gameState?.winner);
  await visible(rematch, 'Rematch (match 1)');
  await visible(menu, 'Menu (match 1)');
  await ecran('10-fin-match');
  await rematch.tap();

  // 8. Revanche, perdue exprès (le bot gagne) : les deux boutons doivent rester visibles après une défaite
  await attendrePhase('fight', 90000);
  await dort(1500);
  await ecran('11-revanche');
  await page.evaluate(() => window.gameHooks.forcerVictoire(1));
  await rematch.waitFor({ state: 'visible', timeout: 30000 });
  resume.gagnant2 = await page.evaluate(() => window.gameState?.winner);
  await visible(rematch, 'Rematch (défaite)');
  await visible(menu, 'Menu (défaite)');
  await ecran('12-fin-defaite');
  await menu.tap();

  // 9. Retour au titre, sans recharger la page
  await play.waitFor({ state: 'visible', timeout: 20000 });
  resume.retourMenu = (await phase()) ?? 'inconnu';
  await ecran('13-retour-titre');
} catch (e) {
  echec(`parcours interrompu : ${String(e).split('\n')[0]}`);
  await capture(page, dir, 'zz-erreur');
}

resume.requetesApi = apiRequetes.length;
resume.requetesApiDetail = [...new Set(apiRequetes)];
resume.getUserMedia = await page.evaluate(() => window.__gum ?? -1).catch(() => -1);
if (resume.requetesApi) echec(`${resume.requetesApi} requête(s) /api/*`);
if (resume.getUserMedia !== 0) echec(`getUserMedia appelé ${resume.getUserMedia} fois`);
if (resume.textesInterdits.length) echec(`${resume.textesInterdits.length} texte(s) visible(s) avec un mot interdit`);
resume.ok = resume.echecs.length === 0;
ecrireResume(dir, resume);
await browser.close();

console.log(JSON.stringify({
  ok: resume.ok, requetesApi: resume.requetesApi, getUserMedia: resume.getUserMedia,
  textesInterdits: resume.textesInterdits, titre: resume.titre, difficulte: resume.difficulte,
  postures: resume.postures, changementsDePosture: resume.changementsDePosture, dureeMatchS: resume.dureeMatchS,
  gagnants: [resume.gagnant1, resume.gagnant2], retourMenu: resume.retourMenu, echecs: resume.echecs,
}, null, 2));
process.exit(resume.ok ? 0 : 1);
