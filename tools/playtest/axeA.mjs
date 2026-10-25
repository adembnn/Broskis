// Axe A « nouveau-joueur » : parcours tactile depuis l'écran titre jusqu'au combat contre le bot,
// puis matchs aux 4 difficultés pilotés par l'humain simulé, Rematch et retour menu.
import { ouvrirPage, capture, ecrireResume, ecrireLisezmoi, etat, attendreJeu, dort, PIXEL7 } from './lib.mjs';

const URL = 'http://localhost:5173/';
const resume = { url: URL, viewport: PIXEL7.viewport, tactile: { ecrans: [], blocage: null }, matchs: [], erreurs: [] };
const t0 = Date.now();

const { browser, page, dir, log } = await ouvrirPage('nouveau-joueur', URL);
try {
  await attendreJeu(page);

  // ---- Partie 1 : navigation tactile uniquement ----
  let premierCombatMs = null;
  let precedent = '';
  for (let i = 0; i < 40; i++) {
    const s = await etat(page);
    const phase = s?.phase || 'inconnue';
    if (phase !== precedent) {
      precedent = phase;
      await dort(400);
      await capture(page, dir, `tactile-${String(i).padStart(2, '0')}-${phase}`);
      const boutons = await page.locator('button:visible').allTextContents().catch(() => []);
      resume.tactile.ecrans.push({ phase, boutons: boutons.map((b) => b.trim()).filter(Boolean) });
    }
    if (phase === 'fight') { premierCombatMs = Date.now() - t0; break; }

    // Choisit un bouton visible à toucher : priorité à l'action qui fait avancer.
    const candidats = await page.locator('button:visible').all();
    if (!candidats.length) { resume.tactile.blocage = `phase ${phase} : aucun bouton visible`; break; }
    const priorites = [/vs ai/i, /easy/i, /play|fight|go|start|next|continue|confirm|ok|battle/i, /random|skip|default/i];
    let choisi = null;
    for (const re of priorites) {
      for (const b of candidats) {
        const t = (await b.textContent().catch(() => '')) || '';
        if (re.test(t)) { choisi = b; break; }
      }
      if (choisi) break;
    }
    if (!choisi) choisi = candidats[0]; // premier bouton visible
    const nom = (await choisi.textContent().catch(() => '?')) || '?';
    try {
      await choisi.tap({ timeout: 3000 });
      resume.tactile.ecrans[resume.tactile.ecrans.length - 1].tap = nom.trim();
    } catch (e) {
      resume.tactile.blocage = `phase ${phase} : tap impossible sur « ${nom.trim()} » (${String(e).slice(0, 120)})`;
      break;
    }
    await dort(900);
  }
  resume.tactile.premierCombatMs = premierCombatMs;
  if (!premierCombatMs && !resume.tactile.blocage) resume.tactile.blocage = 'limite de 40 étapes atteinte sans combat';
  if (premierCombatMs) await capture(page, dir, 'tactile-combat');

  // ---- Partie 2 : matchs aux 4 difficultés via gameHooks + humain simulé ----
  for (const difficulty of ['easy', 'medium', 'hard', 'hardcore']) {
    const t = Date.now();
    const r = await page.evaluate(async ({ difficulty }) => {
      window.__bot?.simHuman?.(true, 42);
      window.gameHooks.startMatch({ vsAI: true, difficulty, seed: 42 });
      return { phase0: window.ctx.state.phase, split: window.ctx.state.split };
    }, { difficulty });
    let fin = null;
    while (Date.now() - t < 300000) {
      await dort(1000);
      const s = await etat(page);
      if (s?.winner != null || s?.phase === 'end') { fin = s; break; }
    }
    const m = {
      difficulty, phaseInitiale: r.phase0, split: r.split,
      dureeMs: Date.now() - t, vainqueur: fin?.winner ?? 'pas de fin (timeout 300 s)',
      pct: fin?.players?.map((p) => Math.round(p.pct)), vies: fin?.players?.map((p) => p.stocks),
    };
    resume.matchs.push(m);
    await capture(page, dir, `match-${difficulty}-fin`);

    // Rematch puis retour menu par les boutons visibles.
    const rematch = page.locator('button:visible', { hasText: /rematch|again|rejouer/i }).first();
    if (await rematch.count()) {
      await rematch.tap().catch(() => {});
      await dort(800);
      resume.matchs[resume.matchs.length - 1].rematch = (await etat(page))?.phase;
      await capture(page, dir, `match-${difficulty}-rematch`);
      // Abandonne le rematch : force la victoire puis retour menu.
      await page.evaluate(() => window.gameHooks.forcerVictoire?.(0)).catch(() => {});
      await dort(1200);
    } else {
      resume.matchs[resume.matchs.length - 1].rematch = 'aucun bouton rematch visible';
    }
    const menu = page.locator('button:visible', { hasText: /menu|title|quit|back|accueil/i }).first();
    if (await menu.count()) await menu.tap().catch(() => {});
    else await page.evaluate(() => location.reload());
    await dort(1200);
    resume.matchs[resume.matchs.length - 1].retourMenu = (await etat(page))?.phase ?? 'page rechargée';
    if ((await etat(page)) == null) { await attendreJeu(page); }
  }
} catch (e) {
  resume.erreurs.push(String(e).slice(0, 500));
} finally {
  ecrireResume(dir, resume);
  ecrireLisezmoi(dir, `# Axe A · nouveau-joueur
- URL : ${URL} (serveur de dev Vite).
- Émulation : Pixel 7 paysage (${PIXEL7.viewport.width}x${PIXEL7.viewport.height}, dsf ${PIXEL7.deviceScaleFactor}, tactile).
- Joué : (1) navigation par taps uniquement depuis l'écran titre vers un combat vs bot (40 étapes max) ; (2) un match complet par difficulté (easy, medium, hard, hardcore), P1 piloté par window.__bot.simHuman(seed 42), stocks par défaut, puis Rematch si le bouton existe, puis retour menu.
- Mesures dans resume.json : écrans traversés + boutons visibles à chaque phase, temps jusqu'au premier combat, durée et vainqueur de chaque match, phase après rematch et après retour menu.
- Limites : les taps choisissent le premier bouton « qui fait avancer » par regex ; un écran sans bouton (panneau non-button, geste attendu) compte comme blocage. Le joueur simulé est le script du dépôt (sim-human.ts), pas un vrai débutant. Pas de mesure de lisibilité tactile des petites cibles.
`);
  await browser.close();
}
console.log('Axe A terminé :', JSON.stringify({ blocage: resume.tactile.blocage, premierCombatMs: resume.tactile.premierCombatMs, matchs: resume.matchs.map((m) => `${m.difficulty}:${m.vainqueur}`) }));
