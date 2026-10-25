// Axe E « conformité-store » : requêtes vers des hôtes externes, demandes de permissions,
// comportement hors-ligne sur le build, erreurs non gérées, textes IA/photo/caméra dans l'UI et src/ui,
// réaction à la perte de focus (visibilitychange).
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync, appendFileSync } from 'node:fs';
import { execSync } from 'node:child_process';
import { join } from 'node:path';
import { PIXEL7, dort, ROOT } from './lib.mjs';

const DIR = join(ROOT, 'reports', 'playtest', 'conformite-store');
mkdirSync(DIR, { recursive: true });
const log = (l) => appendFileSync(join(DIR, 'console.txt'), `[${new Date().toISOString()}] ${l}\n`);

const ESPION = `(() => {
  window.__perms = [];
  const note = (nom) => { try { window.__perms.push({ nom, phase: window.ctx?.state?.phase || 'avant-jeu', pile: (new Error().stack || '').split('\\n').slice(2, 5).join(' | ') }); } catch { window.__perms.push({ nom }); } };
  const wrap = (obj, cle, nom) => { if (obj && obj[cle]) { const f = obj[cle].bind ? obj[cle].bind(obj) : obj[cle]; obj[cle] = (...a) => { note(nom); return f(...a); }; } };
  try { wrap(navigator.mediaDevices, 'getUserMedia', 'getUserMedia'); } catch {}
  try { if (navigator.mediaDevices) navigator.mediaDevices.getUserMedia = ((f) => (...a) => { note('getUserMedia'); return f(...a); })(navigator.mediaDevices.getUserMedia?.bind(navigator.mediaDevices) || (() => Promise.reject('absent'))); } catch {}
  try { if (window.Notification?.requestPermission) { const f = Notification.requestPermission.bind(Notification); Notification.requestPermission = (...a) => { note('Notification.requestPermission'); return f(...a); }; } } catch {}
  try { wrap(navigator.geolocation, 'getCurrentPosition', 'geolocation.getCurrentPosition'); wrap(navigator.geolocation, 'watchPosition', 'geolocation.watchPosition'); } catch {}
  try { if (navigator.clipboard) { for (const k of ['readText', 'read', 'writeText', 'write']) wrap(navigator.clipboard, k, 'clipboard.' + k); } } catch {}
  window.addEventListener('unhandledrejection', (e) => { (window.__rej = window.__rej || []).push(String(e.reason).slice(0, 300)); });
})()`;

const resume = { reseauExterne: [], permissions: [], horsLigne: {}, erreursNonGerees: [], textesIA: { srcUi: [], ecrans: {} }, focus: {} };

// ---------- 5173 : parcours complet sous espionnage ----------
{
  const URL = 'http://localhost:5173/';
  const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling'] });
  const context = await browser.newContext(PIXEL7);
  await context.addInitScript(ESPION);
  const page = await context.newPage();
  page.setDefaultTimeout(15000); // page gelée : les actions échouent en 15 s au lieu de bloquer l'axe
  const externes = new Map();
  page.on('request', (r) => {
    try {
      const h = new URL(r.url()).hostname;
      if (h && h !== 'localhost' && h !== '127.0.0.1') externes.set(r.url(), (await_phase(page)));
    } catch {}
  });
  const await_phase = (p) => p.evaluate(() => window.ctx?.state?.phase || '?').catch(() => '?');
  page.on('pageerror', (e) => { resume.erreursNonGerees.push(`pageerror ${String(e).slice(0, 300)}`); log(`pageerror ${String(e).slice(0, 300)}`); });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log(`console.${m.type()} ${m.text()}`); });
  try {
    await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
    await dort(1500);

    // Textes IA visibles à chaque écran traversé.
    const textesEcran = async (nom) => {
      resume.textesIA.ecrans[nom] = await page.evaluate(() => {
        const re = /photo|caméra|camera|scan|gemini|\bAI\b|\bIA\b|voix|voice|micro|selfie/i;
        const out = new Set();
        for (const el of document.querySelectorAll('body *')) {
          const t = el.childNodes.length && [...el.childNodes].some((n) => n.nodeType === 3 && re.test(n.textContent)) ? el.textContent.trim() : null;
          if (t && el.getBoundingClientRect().width) out.add(t.slice(0, 120));
        }
        return [...out];
      });
    };
    await textesEcran('titre');

    // Ouvre réglages + scandex + aide (textes supplémentaires).
    for (const [nom, re] of [['reglages', /settings|controls/i], ['scandex', /scandex/i], ['aide', /help|aide/i]]) {
      const b = page.locator('button:visible', { hasText: re }).first();
      if (await b.count()) { await b.tap().catch(() => {}); await dort(600); await textesEcran(nom); await page.screenshot({ path: join(DIR, `${nom}.png`) }).catch(() => {}); const r = page.locator('button:visible', { hasText: /back|retour|close|fermer|×/i }).first(); if (await r.count()) await r.tap().catch(() => {}); await dort(400); }
    }

    // Parcours menus vers un match vs AI, puis 30 s de combat espionné (60 s max de menus).
    const tap = async (re) => { const b = page.locator('button:visible', { hasText: re }).first(); if (await b.count()) { await b.tap({ timeout: 8000 }).catch(() => {}); return true; } return false; };
    const tMenus = Date.now();
    await tap(/vs ai/i); await dort(500); await tap(/^medium$/i); await dort(800);
    for (let i = 0; i < 25 && Date.now() - tMenus < 60000; i++) {
      const p = await Promise.race([page.evaluate(() => window.ctx?.state?.phase), dort(10000).then(() => null)]);
      if (!p || p === 'fight') break;
      await Promise.race([textesEcran(p), dort(10000)]);
      const bs = await page.locator('button:visible').all();
      let ok = false;
      for (const b of bs) { const t = (await b.textContent()) || ''; if (!/back|retour/i.test(t)) { await b.tap().catch(() => {}); ok = true; break; } }
      if (!ok) break;
      await dort(900);
    }
    if ((await page.evaluate(() => window.ctx?.state?.phase)) !== 'fight') {
      await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'archipel' }));
      await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
    }
    await textesEcran('combat');
    await page.evaluate(() => window.__bot?.simHuman?.(true, 5));
    await dort(30000);
    await textesEcran('combat-apres-30s');

    // Perte de focus : visibilitychange hidden puis visible. Le jeu met-il en pause ?
    resume.focus = await Promise.race([page.evaluate(async () => {
      const avant = { rt: window.ctx.loop?.realTime ?? null, hidden: document.hidden };
      Object.defineProperty(document, 'hidden', { get: () => true, configurable: true });
      Object.defineProperty(document, 'visibilityState', { get: () => 'hidden', configurable: true });
      document.dispatchEvent(new Event('visibilitychange'));
      window.dispatchEvent(new Event('blur'));
      await new Promise((r) => setTimeout(r, 1500));
      const pendant = { rt: window.ctx.loop?.realTime ?? null, pause: window.ctx.state?.paused ?? window.ctx.state?.phase };
      Object.defineProperty(document, 'hidden', { get: () => false, configurable: true });
      Object.defineProperty(document, 'visibilityState', { get: () => 'visible', configurable: true });
      document.dispatchEvent(new Event('visibilitychange'));
      window.dispatchEvent(new Event('focus'));
      await new Promise((r) => setTimeout(r, 800));
      const apres = { rt: window.ctx.loop?.realTime ?? null, phase: window.ctx.state?.phase };
      return { avancePendantCache: pendant.rt != null && avant.rt != null ? +(pendant.rt - avant.rt).toFixed(2) : null, etatPendant: pendant, phaseApres: apres.phase };
    }), dort(15000).then(() => ({ erreur: 'evaluate focus gelé (15 s)' }))]);

    resume.permissions = await page.evaluate(() => window.__perms || []);
    resume.erreursNonGerees.push(...(await page.evaluate(() => window.__rej || [])).map((r) => `unhandledrejection ${r}`));
    await page.screenshot({ path: join(DIR, 'combat-final.png'), timeout: 20000 }).catch(() => {});
  } catch (e) {
    resume.erreursNonGerees.push(`script ${String(e).slice(0, 300)}`);
  }
  resume.reseauExterne = [...externes.entries()].map(([url, phaseP]) => ({ url, phasePromise: 'voir console.txt' }));
  // phase stockée comme promesse : on remplace par la phase au moment du relevé (meilleur effort).
  for (const e of resume.reseauExterne) { const v = externes.get(e.url); e.phase = typeof v?.then === 'function' ? await Promise.race([v, dort(3000).then(() => '?')]) : v; delete e.phasePromise; }
  await browser.close();
}

// ---------- 4173 : hors-ligne sur le build ----------
{
  const URL = 'http://localhost:4173/';
  const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling'] });
  const context = await browser.newContext(PIXEL7);
  const page = await context.newPage();
  page.setDefaultTimeout(15000);
  const reqExt = [];
  page.on('request', (r) => { try { const h = new URL(r.url()).hostname; if (h && h !== 'localhost' && h !== '127.0.0.1') reqExt.push(r.url()); } catch {} });
  page.on('pageerror', (e) => log(`[build] pageerror ${String(e).slice(0, 300)}`));
  try {
    await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
    await context.setOffline(true);
    const errs = [];
    page.on('pageerror', (e) => errs.push(String(e).slice(0, 200)));
    await page.reload({ waitUntil: 'load', timeout: 60000 }).catch((e) => errs.push(`reload ${String(e).slice(0, 150)}`));
    await dort(3000);
    const pret = await page.evaluate(() => !!(window.gameHooks && window.ctx?.state)).catch(() => false);
    let fightOk = false;
    if (pret) {
      await Promise.race([page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'archipel' })), dort(10000)]).catch((e) => errs.push(`startMatch ${String(e).slice(0, 150)}`));
      fightOk = await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 30000 }).then(() => true).catch(() => false);
    }
    resume.horsLigne = { recharge: true, jeuPret: pret, combatLance: fightOk, erreurs: errs };
    await page.screenshot({ path: join(DIR, 'hors-ligne.png'), timeout: 20000 }).catch(() => {});
  } catch (e) {
    resume.horsLigne = { erreur: String(e).slice(0, 300) };
  }
  resume.reseauExterneBuild = reqExt;
  await browser.close();
}

// ---------- Textes IA dans src/ui (grep, fichier:ligne) ----------
try {
  const out = execSync('grep -rniE "photo|caméra|camera|scan|gemini|\\bAI\\b|voix|voice|micro|selfie" src/ui --include="*.ts" -n', { cwd: ROOT, encoding: 'utf8' });
  resume.textesIA.srcUi = out.trim().split('\n').map((l) => l.slice(0, 200));
} catch { resume.textesIA.srcUi = []; }

writeFileSync(join(DIR, 'resume.json'), JSON.stringify(resume, null, 2));
writeFileSync(join(DIR, 'LISEZMOI.md'), `# Axe E · conformité-store
- URLs : http://localhost:5173/ (dev, parcours espionné) et http://localhost:4173/ (build, test hors-ligne).
- Émulation : Pixel 7 paysage, tactile.
- Joué : titre → réglages/scandex/aide si boutons présents → menus vers un match vs AI medium → 30 s de combat (simHuman seed 5) → simulation perte de focus (visibilitychange hidden 1,5 s puis visible). Sur le build : chargement, setOffline(true), reload, tentative de combat.
- Mesures : requêtes vers hôte ≠ localhost (page.on request) ; permissions espionnées via addInitScript (getUserMedia, Notification.requestPermission, geolocation, clipboard.*) avec phase + pile ; pageerror + unhandledrejection ; textes visibles contenant photo/caméra/scan/AI/IA/Gemini/voix/micro par écran + grep src/ui fichier:ligne ; avance de ctx.loop.realTime pendant le focus perdu.
- Limites : l'espion de permissions est injecté avant les scripts de la page mais une API appelée via une référence capturée plus tôt pourrait échapper ; la simulation de focus force document.hidden (pas un vrai onglet caché du système) ; la phase associée à chaque requête externe est relevée au mieux ; l'hors-ligne couvre reload + lancement de combat, pas les fonctionnalités réseau optionnelles une par une.
`);
console.log('Axe E terminé :', JSON.stringify({ externes: resume.reseauExterne.length, permissions: resume.permissions.length, horsLigne: resume.horsLigne }));
