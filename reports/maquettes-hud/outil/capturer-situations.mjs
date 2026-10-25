// Capture les huit maquettes de situation (A2/A3 × bande, boss, ramassage, super) à 915x412, dpr 2,
// avec les contrôles de capturer-pouce.mjs (perso caché, zone sûre, chevauchements, cibles < 48 px, texte coupé),
// puis la planche planche-A2-A3.png.
// Lancer depuis la racine : node reports/maquettes-hud/outil/capturer-situations.mjs [A2-bande ...]
import { chromium } from 'playwright';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const DIR = join(import.meta.dirname, '..');
const OUT = join(DIR, 'captures');
const PERSO = { x: 345, y: 208, w: 140, h: 127 };
const browser = await chromium.launch();
let echecs = 0;

// Contrôles de capturer.mjs, recopiés à l'identique
function controler({ perso, bord }) {
  const W = innerWidth, H = innerHeight;
  document.querySelectorAll('.transitoire').forEach((e) => (e.style.visibility = 'hidden'));
  const pb = [];
  const blocs = [...document.querySelectorAll('[data-bloc]')].filter((e) => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0);
  const R = (e) => e.getBoundingClientRect();
  const inter = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
  const P = { left: perso.x, top: perso.y, right: perso.x + perso.w, bottom: perso.y + perso.h };
  for (let i = 0; i < blocs.length; i++) {
    const a = R(blocs[i]);
    const nomA = blocs[i].dataset.bloc;
    if (!blocs[i].classList.contains('transitoire') && inter(a, P) > 0) pb.push(`cache le perso : ${nomA}`);
    if (!blocs[i].hasAttribute('data-hors-bord') && (a.left < bord - 0.5 || a.top < bord - 0.5 || a.right > W - bord + 0.5 || a.bottom > H - bord + 0.5)) pb.push(`hors zone sûre : ${nomA} [${a.left | 0},${a.top | 0},${a.right | 0},${a.bottom | 0}]`);
    for (let j = i + 1; j < blocs.length; j++) {
      if (blocs[i].contains(blocs[j]) || blocs[j].contains(blocs[i])) continue;
      const s = inter(a, R(blocs[j]));
      if (s > 4) pb.push(`chevauchement : ${nomA} / ${blocs[j].dataset.bloc} (${s | 0} px²)`);
    }
  }
  for (const e of document.querySelectorAll('.btn, .tap')) {
    if (getComputedStyle(e).display === 'none') continue;
    const b = e.getBoundingClientRect();
    if (b.width && (b.width < 47.5 || b.height < 47.5)) pb.push(`cible < 48 px : ${e.dataset.bloc || e.className} (${b.width | 0}x${b.height | 0})`);
  }
  for (const e of document.querySelectorAll('.hud *')) {
    if (e.children.length === 0 && e.textContent.trim() && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).overflow !== 'visible') pb.push(`texte coupé : ${e.textContent.trim()}`);
  }
  document.querySelectorAll('.transitoire').forEach((e) => (e.style.visibility = ''));
  const rects = blocs.filter((e) => !e.classList.contains('transitoire')).map((e) => { const r = R(e); return { nom: e.dataset.bloc, l: r.left, t: r.top, r: r.right, b: r.bottom }; });
  // pour le décompte : boutons visibles dans la moitié droite, sous le pouce
  const pouce = [...document.querySelectorAll('.btn, .tap')].filter((e) => { const b = e.getBoundingClientRect(); return getComputedStyle(e).display !== 'none' && b.width && (b.left + b.right) / 2 > W * 0.6 && (b.top + b.bottom) / 2 > H * 0.45; }).length;
  return { pb, rects, pouce };
}

const TOUTES = ['bande', 'boss', 'ramassage', 'super'].flatMap((s) => [`A2-${s}`, `A3-${s}`]);
const LISTE = process.argv.length > 2 ? process.argv.slice(2) : TOUTES;
for (const m of LISTE) {
  const page = await browser.newPage({ viewport: { width: 915, height: 412 }, deviceScaleFactor: 2 });
  await page.goto(pathToFileURL(join(DIR, `${m}.html`)).href);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: join(OUT, `${m}.png`) });
  const r = await page.evaluate(controler, { perso: PERSO, bord: 24 });
  if (r.pb.length) echecs++;
  console.log(m, `boutons sous le pouce droit : ${r.pouce}`, r.pb.length ? '\n  ' + r.pb.join('\n  ') : 'OK');
  await page.close();
}

const pl = await browser.newPage({ viewport: { width: 1920, height: 900 }, deviceScaleFactor: 1 });
await pl.goto(pathToFileURL(join(DIR, 'planche-A2-A3.html')).href);
await pl.evaluate(() => document.fonts.ready);
await pl.waitForTimeout(400);
await pl.screenshot({ path: join(DIR, 'planche-A2-A3.png'), fullPage: true });
await browser.close();
console.log(echecs ? `${echecs} capture(s) avec défauts` : 'Toutes les captures passent les contrôles');
process.exitCode = echecs ? 1 : 0;
