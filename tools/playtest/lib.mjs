// Bibliothèque commune des axes de playtest (campagne Play Store, solo sans IA).
// Chaque axe produit dans reports/playtest/<axe>/ : resume.json, console.txt, captures, LISEZMOI.md.
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync, appendFileSync, readdirSync, statSync } from 'node:fs';
import { join, extname } from 'node:path';

export const ROOT = join(import.meta.dirname, '..', '..');
export const OUT = (axe) => join(ROOT, 'reports', 'playtest', axe);

// Émulation mobile commune : Pixel 7 en paysage.
export const PIXEL7 = {
  viewport: { width: 915, height: 412 },
  deviceScaleFactor: 2.625,
  isMobile: true,
  hasTouch: true,
  userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36',
};

export function axeDir(axe) {
  const d = OUT(axe);
  mkdirSync(d, { recursive: true });
  return d;
}

// Ouvre un navigateur + page instrumentée : console.txt reçoit erreurs/avertissements console,
// pageerror et requêtes échouées, horodatés. Retourne { browser, context, page, log }.
export async function ouvrirPage(axe, url, { contexte = PIXEL7, headless = true } = {}) {
  const dir = axeDir(axe);
  const log = (ligne) => appendFileSync(join(dir, 'console.txt'), `[${new Date().toISOString()}] ${ligne}\n`);
  const browser = await chromium.launch({
    headless,
    args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default',
      '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
      '--disable-backgrounding-occluded-windows'],
  });
  const context = await browser.newContext(contexte);
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log(`console.${m.type()} ${m.text()}`); });
  page.on('pageerror', (e) => log(`pageerror ${String(e).slice(0, 500)}`));
  page.on('requestfailed', (r) => log(`requestfailed ${r.url()} ${r.failure()?.errorText || ''}`));
  page.on('response', (r) => { if (r.status() >= 400) log(`http ${r.status()} ${r.url()}`); });
  await page.goto(url, { waitUntil: 'load', timeout: 120000 });
  return { browser, context, page, log, dir };
}

export async function capture(page, dir, nom) {
  const p = join(dir, `${nom}.png`);
  try { await page.screenshot({ path: p }); } catch (e) { appendFileSync(join(dir, 'console.txt'), `[${new Date().toISOString()}] capture ${nom} échouée : ${e}\n`); }
  return p;
}

export function ecrireResume(dir, data) {
  writeFileSync(join(dir, 'resume.json'), JSON.stringify(data, null, 2));
}

export function ecrireLisezmoi(dir, texte) {
  writeFileSync(join(dir, 'LISEZMOI.md'), texte);
}

export async function etat(page) {
  return page.evaluate(() => {
    const st = window.ctx?.state || window.gameState;
    if (!st) return null;
    return {
      phase: st.phase, winner: st.winner, timerLeft: st.timerLeft, mapId: st.mapId,
      split: st.split, vsAI: st.vsAI, difficulty: st.difficulty,
      players: st.players?.map((p) => ({
        pos: p.pos ? p.pos.map((v) => +(+v).toFixed(3)) : null,
        vel: p.vel ? p.vel.map((v) => +(+v).toFixed(3)) : null,
        pct: p.pct, stocks: p.stocks, blocking: p.blocking,
      })),
    };
  });
}

export async function attendreJeu(page, timeout = 120000) {
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout });
}

// Taille d'un dossier par extension de fichier.
export function taillesParType(dir) {
  const out = {};
  const walk = (d) => {
    for (const e of readdirSync(d, { withFileTypes: true })) {
      const p = join(d, e.name);
      if (e.isDirectory()) walk(p);
      else {
        const ext = (extname(e.name) || '(sans)').toLowerCase();
        out[ext] = out[ext] || { n: 0, octets: 0 };
        out[ext].n++; out[ext].octets += statSync(p).size;
      }
    }
  };
  walk(dir);
  return out;
}

export const dort = (ms) => new Promise((r) => setTimeout(r, ms));
