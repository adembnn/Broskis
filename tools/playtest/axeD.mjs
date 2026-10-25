// Axe D « image » : captures de chaque écran dans 4 tailles (640x360, 915x412, 1280x800 paysage,
// 412x915 portrait) + moments de combat précis + débordements de texte (scrollWidth > clientWidth).
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync, appendFileSync } from 'node:fs';
import { join } from 'node:path';
import { PIXEL7, dort, ROOT } from './lib.mjs';

const URL = 'http://localhost:5173/';
const DIR = join(ROOT, 'reports', 'playtest', 'image');
mkdirSync(DIR, { recursive: true });
const TAILLES = [
  ['640x360', { viewport: { width: 640, height: 360 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2, userAgent: PIXEL7.userAgent }],
  ['915x412', PIXEL7],
  ['1280x800', { viewport: { width: 1280, height: 800 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1.5, userAgent: 'Mozilla/5.0 (Linux; Android 14; Tablet) AppleWebKit/537.36 Chrome/126.0 Safari/537.36' }],
  ['412x915-portrait', { viewport: { width: 412, height: 915 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2.625, userAgent: PIXEL7.userAgent }],
];
const resume = { url: URL, tailles: {}, debordements: [] };

const phase = (page) => page.evaluate(() => window.ctx?.state?.phase || null);

async function debordements(page, taille, etape) {
  const liste = await page.evaluate(() => {
    const out = [];
    for (const el of document.querySelectorAll('body *')) {
      const r = el.getBoundingClientRect();
      if (!r.width || !r.height) continue;
      if ((el.scrollWidth > el.clientWidth + 2 || el.scrollHeight > el.clientHeight + 2) && el.textContent?.trim()) {
        out.push({ tag: el.tagName, cls: String(el.className).slice(0, 60), texte: el.textContent.trim().slice(0, 80) });
      }
    }
    return out.slice(0, 30);
  });
  for (const d of liste) resume.debordements.push({ taille, etape, ...d });
}

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling'] });
for (const [nom, ctxOpts] of TAILLES) {
  const context = await browser.newContext(ctxOpts);
  const page = await context.newPage();
  page.setDefaultTimeout(15000); // une page gelée ne doit pas bloquer l'axe : toute action échoue en 15 s
  const log = (l) => appendFileSync(join(DIR, 'console.txt'), `[${new Date().toISOString()}] [${nom}] ${l}\n`);
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log(`console.${m.type()} ${m.text()}`); });
  page.on('pageerror', (e) => log(`pageerror ${String(e).slice(0, 300)}`));
  const shot = async (etape) => { await page.screenshot({ path: join(DIR, `${nom}-${etape}.png`), timeout: 20000 }).catch((e) => log(`capture ${etape} échouée : ${String(e).slice(0, 120)}`)); await Promise.race([debordements(page, nom, etape), dort(15000)]).catch(() => {}); };
  resume.tailles[nom] = { etapes: [] };
  try {
    await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
    await dort(600);
    await shot('titre'); resume.tailles[nom].etapes.push('titre');

    // Réglages + aide si accessibles depuis le titre.
    for (const [etape, re] of [['reglages', /settings|réglages|controls/i], ['aide', /help|aide|\?/i]]) {
      const b = page.locator('button:visible', { hasText: re }).first();
      if (await b.count()) { await b.tap().catch(() => {}); await dort(500); await shot(etape); resume.tailles[nom].etapes.push(etape); const retour = page.locator('button:visible', { hasText: /back|retour|close|fermer|×/i }).first(); if (await retour.count()) await retour.tap().catch(() => {}); await dort(400); }
    }

    // Parcours menus : vs AI -> difficulté, captures à chaque changement de phase.
    // Garde-fou : 60 s maximum pour tout le parcours de menus, puis lancement direct.
    const tap = async (re) => { const b = page.locator('button:visible', { hasText: re }).first(); if (await b.count()) { await b.tap({ timeout: 8000 }).catch(() => {}); return true; } return false; };
    const tMenus = Date.now();
    await tap(/vs ai/i); await dort(500);
    await tap(/^easy$/i); await dort(800);
    let prec = '';
    for (let i = 0; i < 25 && Date.now() - tMenus < 60000; i++) {
      const p = await Promise.race([phase(page), dort(10000).then(() => null)]);
      if (p && p !== prec) { prec = p; await dort(500); await shot(`menu-${p}`); resume.tailles[nom].etapes.push(`menu-${p}`); }
      if (p === 'fight' || p == null) break;
      // Fait avancer : n'importe quel bouton visible non « back ».
      const bs = await page.locator('button:visible').all();
      let avance = false;
      for (const b of bs) { const t = (await b.textContent()) || ''; if (!/back|retour|×|close/i.test(t)) { await b.tap({ timeout: 8000 }).catch(() => {}); avance = true; break; } }
      if (!avance) break;
      await dort(900);
    }
    if ((await phase(page)) !== 'fight') {
      // Secours : lancement direct.
      await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'archipel' }));
      await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
    }
    await dort(800);
    await shot('combat-debut'); resume.tailles[nom].etapes.push('combat-debut');

    // Moments de combat : coup reçu (pct qui monte), parade, éjection, fin.
    let pct0 = await Promise.race([page.evaluate(() => window.ctx.state.players[0].pct), dort(10000).then(() => 0)]);
    let pris = false, parade = false, eject = false;
    await Promise.race([page.evaluate(() => { window.__hitflag = {}; const b = window.ctx.bus; b.on('parry:result', (e) => { if (e.player === 0) window.__hitflag.parry = e.grade; }); b.on('stock:lost', (e) => { if (e.player === 0) window.__hitflag.stock = true; }); }), dort(10000)]);
    const tf = Date.now();
    while (Date.now() - tf < 90000 && !(pris && parade && eject)) {
      const s = await Promise.race([
        page.evaluate(() => ({ pct: window.ctx.state.players[0].pct, phase: window.ctx.state.phase, flags: window.__hitflag })),
        dort(10000).then(() => null),
      ]);
      if (!s) break; // page gelée : on sort du combat
      if (!pris && s.pct > pct0 + 1) { pris = true; await shot('combat-coup-recu'); resume.tailles[nom].etapes.push('combat-coup-recu'); }
      if (!parade && s.flags?.parry) { parade = true; await shot('combat-parade'); resume.tailles[nom].etapes.push('combat-parade'); }
      if (!eject && s.flags?.stock) { eject = true; await dort(150); await shot('combat-ejection'); resume.tailles[nom].etapes.push('combat-ejection'); }
      if (s.phase === 'end') break;
      // Le joueur test essaie de parer périodiquement et de se battre.
      if (!parade && Math.random() < 0.3) await page.evaluate(() => { window.gameHooks.input(0, 'parry', true); setTimeout(() => window.gameHooks.input(0, 'parry', false), 150); });
      await dort(400);
    }
    await page.evaluate(() => window.gameHooks.forcerVictoire?.(1)).catch(() => {});
    await dort(1500);
    await shot('combat-fin'); resume.tailles[nom].etapes.push('combat-fin');
    await dort(1000);
    await shot('fin'); resume.tailles[nom].etapes.push('fin');
  } catch (e) {
    resume.tailles[nom].erreur = String(e).slice(0, 300);
  }
  await context.close();
}
await browser.close();
writeFileSync(join(DIR, 'resume.json'), JSON.stringify(resume, null, 2));
writeFileSync(join(DIR, 'LISEZMOI.md'), `# Axe D · image
- URL : ${URL} (serveur de dev Vite).
- Tailles : ${TAILLES.map(([n]) => n).join(', ')}, toutes tactiles/mobiles.
- Joué : pour chaque taille, capture du titre, réglages et aide si joignables par bouton, parcours des menus (vs AI → easy → taps sur le premier bouton non-« back » jusqu'à fight, secours startMatch sinon), puis en combat : début, coup reçu (pct P1 qui augmente), parade (event parry:result), éjection (stock:lost +150 ms), fin via forcerVictoire, écran de fin.
- Mesures : resume.json liste les étapes capturées par taille et tous les éléments DOM visibles dont scrollWidth/scrollHeight dépasse clientWidth/clientHeight (> 2 px) avec tag/classe/texte.
- Limites : 90 s max pour obtenir coup reçu + parade + éjection (le bot peut ne pas coopérer ; les moments non obtenus manquent dans les captures) ; la « parade » dépend du timing aléatoire des appuis ; les débordements sont mesurés sur le DOM du HUD, pas sur le canvas WebGL (texte 3D non couvert) ; portrait = taille imposée, le jeu peut être pensé paysage seul.
`);
console.log('Axe D terminé :', JSON.stringify({ tailles: Object.keys(resume.tailles), debordements: resume.debordements.length }));
