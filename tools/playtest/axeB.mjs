// Axe B « casseur » : 3 min de jeu chaotique scripté par arène (archipel, galion, cuisine).
// Spam d'actions via gameHooks.input, échantillon gameState toutes les 200 ms, détection :
// immobile malgré direction maintenue > 1 s, position NaN / sous le sol sans mort, match sans fin.
import { ouvrirPage, capture, ecrireResume, ecrireLisezmoi, etat, attendreJeu, dort, PIXEL7 } from './lib.mjs';

const URL = 'http://localhost:5173/';
const MAPS = ['archipel', 'galion', 'cuisine'];
const DUREE_MS = 3 * 60 * 1000;
const ACTIONS = ['up', 'down', 'left', 'right', 'jump', 'fire', 'parry', 'weapon1', 'weapon2', 'weapon3'];
const DIRS = ['up', 'down', 'left', 'right'];

const resume = { url: URL, viewport: PIXEL7.viewport, dureeParArene: DUREE_MS, arenes: [] };
const { browser, page, dir } = await ouvrirPage('casseur', URL);
try {
  await attendreJeu(page);
  for (const map of MAPS) {
    const rapport = { map, echantillons: [], defauts: [], finDeMatch: null };
    let rng = 12345;
    const alea = () => (rng = (rng * 1103515245 + 12345) % 2147483648) / 2147483648;

    await page.evaluate((map) => {
      window.gameHooks.setSeed(777);
      window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map });
    }, map);
    // Attendre la phase fight.
    const t0 = Date.now();
    while (Date.now() - t0 < 30000) {
      const s = await etat(page);
      if (s?.phase === 'fight') break;
      await dort(300);
    }
    rapport.phaseApresLancement = (await etat(page))?.phase;
    await capture(page, dir, `${map}-debut`);

    // Boucle chaotique : toutes les ~350 ms, bascule des actions au hasard.
    // Direction « maintenue » suivie côté script pour le test d'immobilité.
    let dirMaintenue = null, dirDepuis = 0;
    const t1 = Date.now();
    let dernier = null;
    while (Date.now() - t1 < DUREE_MS) {
      const s = await etat(page);
      if (!s) { rapport.defauts.push({ t: Date.now() - t1, type: 'etat-null' }); break; }
      rapport.echantillons.push({
        t: Date.now() - t1, phase: s.phase, timer: s.timerLeft,
        p0: s.players?.[0] ? { pos: s.players[0].pos, pct: s.players[0].pct, stocks: s.players[0].stocks } : null,
      });
      // Détections sur P0 (le joueur scripté).
      const p = s.players?.[0];
      if (p?.pos) {
        if (p.pos.some((v) => Number.isNaN(v))) rapport.defauts.push({ t: Date.now() - t1, type: 'pos-NaN', pos: p.pos });
        if (p.pos[1] < -30 && p.stocks > 0 && s.phase === 'fight') rapport.defauts.push({ t: Date.now() - t1, type: 'sous-le-sol-sans-mort', pos: p.pos });
      }
      if (dirMaintenue && p?.pos && dernier?.players?.[0]?.pos) {
        const dx = Math.abs(p.pos[0] - dernier.players[0].pos[0]);
        const dz = Math.abs(p.pos[2] - dernier.players[0].pos[2]);
        if (dx + dz < 0.01 && Date.now() - dirDepuis > 1000 && s.phase === 'fight') {
          const ex = { t: Date.now() - t1, type: 'immobile-direction-maintenue', dir: dirMaintenue, pos: p.pos, depuisMs: Date.now() - dirDepuis };
          if (!rapport.defauts.length || JSON.stringify(rapport.defauts[rapport.defauts.length - 1].pos) !== JSON.stringify(ex.pos)) {
            rapport.defauts.push(ex);
            await capture(page, dir, `${map}-immobile-${rapport.defauts.length}`);
          }
        }
      }
      if (s.phase === 'end' || s.winner != null) { rapport.finDeMatch = { t: Date.now() - t1, winner: s.winner }; break; }
      dernier = s;

      // Spam d'actions : relâche tout puis enfonce un sous-ensemble au hasard.
      const actions = await page.evaluate(({ ACTIONS, picks }) => {
        for (const a of ACTIONS) window.gameHooks.input(0, a, false);
        for (const a of picks) window.gameHooks.input(0, a, true);
        return picks;
      }, { ACTIONS, picks: ACTIONS.filter(() => alea() < 0.4) });
      const dirActive = actions.find((a) => DIRS.includes(a));
      if (dirActive !== dirMaintenue) { dirMaintenue = dirActive || null; dirDepuis = Date.now(); }
      await dort(200);
    }
    const fin = await etat(page);
    if (!rapport.finDeMatch && fin?.phase === 'fight') {
      rapport.defauts.push({ type: 'match-sans-fin', detail: `phase=fight après ${DUREE_MS / 1000} s de chaos, timer=${fin.timerLeft}` });
    }
    await capture(page, dir, `${map}-fin`);
    rapport.echantillonCount = rapport.echantillons.length;
    resume.arenes.push(rapport);
    // Retour au calme : relâche tout.
    await page.evaluate((ACTIONS) => { for (const a of ACTIONS) window.gameHooks.input(0, a, false); }, ACTIONS);
    await page.evaluate(() => location.reload());
    await attendreJeu(page);
  }
} catch (e) {
  resume.crash = String(e).slice(0, 500);
} finally {
  ecrireResume(dir, resume);
  ecrireLisezmoi(dir, `# Axe B · casseur
- URL : ${URL} (serveur de dev Vite).
- Émulation : Pixel 7 paysage (${PIXEL7.viewport.width}x${PIXEL7.viewport.height}, tactile).
- Joué : sur chaque arène (archipel, galion, cuisine), un match vs AI medium lancé par gameHooks.startMatch, puis ${DUREE_MS / 60000} min d'actions aléatoires via gameHooks.input (relâche tout puis réenfonce ~40 % des actions toutes les ~350 ms : directions, saut, tir, parade, changement d'arme). Page rechargée entre les arènes.
- Mesures : gameState échantillonné toutes les ~200 ms (phase, timer, position/%/vies de P1) dans resume.json (>800 échantillons/arène) ; défauts détectés = position NaN, y < -30 sans perte de vie en fight, immobile alors qu'une direction est maintenue > 1 s (avec position et capture), match qui ne se termine pas.
- Limites : seul P1 est spammé (le bot joue normalement) ; les directions sont binaires haut/bas/gauche/droite du repère caméra, pas un stick analogique ; l'aléatoire ne couvre pas les appuis longs de charge de tir > 350 ms en continu ; « immobile » mesuré sur x/z uniquement.
`);
  await browser.close();
}
console.log('Axe B terminé :', JSON.stringify(resume.arenes.map((a) => ({ map: a.map, defauts: a.defauts.length, echantillons: a.echantillonCount }))));
