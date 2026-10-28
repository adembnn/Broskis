// Banc de la courbe de difficulté (fiche #18) : duels 1v1 joués en vrai dans le moteur (Playwright, sans rendu),
// P1 = humain simulé (src/gameplay/ai/sim-human.ts) à 3 profils, P2 = le bot existant (src/gameplay/ai/bot.ts).
// Le moteur ne gère que 2 combattants (fiche #22) : on mesure en duel, jamais une bande de 3 bots ni un boss.
//
// Aucun fichier de src/ n'est modifié : un petit plugin Vite, actif seulement pendant le banc, ajoute deux crochets
//   - window.__botOverride : champs de BotLevel qui remplacent ceux du niveau choisi (leviers intermédiaires) ;
//   - window.__SimHuman    : la classe de l'humain simulé, pour lui donner un profil faible / moyen / bon.
//
// Lancer depuis une copie du jeu qui a la règle de K.O. de la fiche #32 (barre de vie), par exemple main + la branche
// claude/sad-shirley-684449 fusionnée sans commit :
//   node <ce fichier> --racine C:/.../sim-18 --plan plan.json --paralleles 6 --sortie resultats.json
// plan.json = liste de « cases » : { id, humain: faible|moyen|bon, niveau: easy|medium|hard|hardcore,
//   override?: {...BotLevel}, hpBot?: n, hpJoueur?: n, viesBot?: n, viesJoueur?: n, matchs: n, map?: id }
import { chromium } from 'playwright';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const racine = path.resolve(opt('--racine', process.cwd()));
const plan = JSON.parse(readFileSync(opt('--plan', 'plan.json'), 'utf8'));
const paralleles = Number(opt('--paralleles', '4'));
const sortie = opt('--sortie', 'resultats.json');
const port = Number(opt('--port', '5418'));
const graine = Number(opt('--graine', '1800'));

export const HUMAINS = {
  // Débutant : voit tard, bloque rarement, tire lentement.
  faible: { reactionS: 0.55, blockChance: 0.2, fireDelayS: [1.0, 2.2] },
  // Profil d'origine du banc RTBOT (sim-human.ts, AVERAGE_HUMAN).
  moyen: { reactionS: 0.3, blockChance: 0.5, fireDelayS: [0.3, 0.9] },
  // Bon joueur : voit vite, bloque presque tout, enchaîne les tirs.
  bon: { reactionS: 0.18, blockChance: 0.8, fireDelayS: [0.1, 0.35] },
};

// --- Serveur Vite de dev avec les deux crochets de banc (rien n'est écrit sur disque) ---
const { createServer } = await import(pathToFileURL(path.join(racine, 'node_modules/vite/dist/node/index.js')).href);
const crochets = {
  name: 'banc-difficulte-18',
  enforce: 'pre',
  transform(code, id) {
    const f = id.replace(/\\/g, '/');
    if (f.endsWith('/src/gameplay/ai/levels.ts')) {
      return `${code}\nconst __origBotLevel = botLevel;\n// @ts-ignore banc #18\nbotLevel = (d) => ({ ...__origBotLevel(d), ...((window as any).__botOverride ?? {}) });\n`;
    }
    if (f.endsWith('/src/gameplay/ai/index.ts')) return `${code}\n(window as any).__SimHuman = SimHuman;\n`;
    return null;
  },
};
const server = await createServer({ root: racine, configFile: path.join(racine, 'vite.config.ts'), logLevel: 'error', server: { port, strictPort: true }, plugins: [crochets] });
await server.listen();
const url = `http://localhost:${port}/`;
console.log(`Vite (banc) sur ${url}`);

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
const stop = async () => { await browser.close().catch(() => {}); await server.close().catch(() => {}); };

async function newPage() {
  const page = await (await browser.newContext({ viewport: { width: 640, height: 360 } })).newPage();
  page.on('pageerror', (e) => console.log('  [erreur page]', String(e).slice(0, 160)));
  await page.goto(url, { waitUntil: 'load', timeout: 180000 });
  await page.waitForFunction(() => window.gameHooks && window.__bot && window.ctx && window.__SimHuman, null, { timeout: 180000 });
  await page.evaluate((HUMAINS) => {
    window.ctx.three.renderer.render = () => {};
    window.ctx.three.uiRoot.style.display = 'none';
    const log = { hits: [0, 0], dmg: [0, 0], perfect: [0, 0], fire: [0, 0], stock: [0, 0], daze: [0, 0], firstHitT: null };
    window.__log18 = log;
    const b = window.ctx.bus;
    const t = () => window.__lsmash?.runtime(0)?.fightTime ?? 0;
    b.on('match:start', () => { Object.assign(log, { hits: [0, 0], dmg: [0, 0], perfect: [0, 0], fire: [0, 0], stock: [0, 0], daze: [0, 0], firstHitT: null }); });
    b.on('hit', ({ attacker, damage }) => { log.hits[attacker] += 1; log.dmg[attacker] += damage ?? 0; if (log.firstHitT == null) log.firstHitT = t(); });
    b.on('parry:result', ({ player, grade }) => { if (grade === 'perfect') log.perfect[player] += 1; });
    b.on('fire', ({ player }) => { log.fire[player] += 1; });
    b.on('stock:lost', ({ player }) => { log.stock[player] += 1; });
    b.on('daze', ({ player, on }) => { if (on) log.daze[player] += 1; });
    // Humains simulés : un par profil, branchés sur la boucle avant le gameplay (ordre 39, comme le bot).
    window.__sims = {};
    for (const [k, prof] of Object.entries(HUMAINS)) window.__sims[k] = new window.__SimHuman(window.ctx, 0, prof, 7);
    window.__simActif = null;
    window.ctx.loop.addSystem('banc18-sim', () => { window.__simActif?.step(); }, 39);
  }, HUMAINS);
  return page;
}

async function playMatch(page, cas, seed) {
  await page.evaluate(({ cas, seed }) => {
    for (const s of Object.values(window.__sims)) s.stop();
    window.__botOverride = cas.override ?? null;
    window.__simActif = window.__sims[cas.humain];
    window.__simActif.start(seed);
    window.gameHooks.startMatch({ vsAI: true, difficulty: cas.niveau, map: cas.map ?? 'archipel', seed, stocks: 2 });
    const P = window.ctx.state.players;
    const base = P[0].fighter;
    // Même combattant des deux côtés (seuls les PV changent) : la différence vient des réflexes, pas du perso.
    P[0].fighter = { ...base, hpMax: cas.hpJoueur ?? 100 }; P[0].hp = cas.hpJoueur ?? 100;
    P[1].fighter = { ...base, hpMax: cas.hpBot ?? 100 }; P[1].hp = cas.hpBot ?? 100;
    P[0].stocks = cas.viesJoueur ?? 2; P[1].stocks = cas.viesBot ?? 2;
  }, { cas, seed });
  const t0 = Date.now();
  for (;;) {
    await page.waitForTimeout(500);
    const w = await page.evaluate(() => window.ctx.state.winner);
    if (w != null || Date.now() - t0 > 420000) break;
  }
  return page.evaluate(() => {
    const st = window.ctx.state;
    return { winner: st.winner, fightTime: +(window.__lsmash?.runtime(0)?.fightTime ?? 0).toFixed(1), hp: st.players.map((p) => p.hp), stocks: st.players.map((p) => p.stocks), suddenDeath: st.suddenDeath, log: JSON.parse(JSON.stringify(window.__log18)), realTime: window.ctx.loop.realTime };
  });
}

const jobs = [];
for (const cas of plan) for (let i = 0; i < cas.matchs; i++) jobs.push({ cas, seed: graine + i * 31 });
const total = jobs.length;
const results = [];
async function worker(w) {
  const page = await newPage();
  for (;;) {
    const job = jobs.shift();
    if (!job) break;
    try {
      const r = await playMatch(page, job.cas, job.seed);
      results.push({ id: job.cas.id, ...job.cas, seed: job.seed, ...r });
      console.log(`[p${w}] ${results.length}/${total} ${job.cas.id.padEnd(22)} ${r.winner === 0 ? 'JOUEUR' : r.winner === 1 ? 'bot   ' : '—     '} ${String(r.fightTime).padStart(6)} s  coups j/b ${r.log.hits.join('/')}`);
      writeFileSync(sortie, JSON.stringify(results, null, 1));
    } catch (e) { console.log(`[p${w}] ${job.cas.id} perdu : ${String(e).slice(0, 140)}`); }
  }
  await page.context().close();
}
try { await Promise.all(Array.from({ length: paralleles }, (_, i) => worker(i))); } finally { await stop(); }
writeFileSync(sortie, JSON.stringify(results, null, 1));
console.log(`${results.length} matchs → ${sortie}`);
