// Capture les maquettes A, B, C à 915x412 et 640x360 (dpr 2), états début et parade, puis la planche.
// Mesure : part de l'écran sous un HUD opaque, sous une commande translucide, et contrôles
// (chevauchements, perso caché, zone sûre de 24 px, cibles < 48 px, textes qui débordent).
// Lancer depuis la racine du dépôt : node reports/maquettes-hud/outil/capturer.mjs
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const DIR = join(import.meta.dirname, '..');
const OUT = join(DIR, 'captures');
// Rectangle du perso du joueur sur chaque fond (mesuré sur fond.png et fond-640.png, px CSS)
const PERSO = { 915: { x: 345, y: 208, w: 140, h: 127 }, 640: { x: 220, y: 185, w: 120, h: 112 } };
const TAILLES = [[915, 412], [640, 360]];
const browser = await chromium.launch();
const bilan = {};
let echecs = 0;

for (const m of ['A', 'B', 'C']) {
  for (const [w, h] of TAILLES) {
    for (const etat of ['', '-parade']) {
      const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
      await page.goto(pathToFileURL(join(DIR, `${m}.html`)).href + (etat ? '#parade' : ''));
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(200);
      const nom = `${m}-${w}${etat}`;
      await page.screenshot({ path: join(OUT, `${nom}.png`) });
      const r = await page.evaluate(({ perso, bord }) => {
        const W = innerWidth, H = innerHeight, pas = 2;
        // Mesure hors bandeaux éphémères (GO!, PERFECT!)
        document.querySelectorAll('.transitoire').forEach((e) => (e.style.visibility = 'hidden'));
        let op = 0, tr = 0, n = 0;
        for (let y = 1; y < H; y += pas) for (let x = 1; x < W; x += pas) {
          n++;
          const e = document.elementFromPoint(x, y);
          if (!e || e === document.body || e === document.documentElement || e.classList.contains('scene') || e.classList.contains('hud')) continue;
          if (e.closest('.trans')) tr++; else op++;
        }
        const pb = [];
        const blocs = [...document.querySelectorAll('[data-bloc]')].filter((e) => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0);
        const R = (e) => e.getBoundingClientRect();
        const inter = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
        const P = { left: perso.x, top: perso.y, right: perso.x + perso.w, bottom: perso.y + perso.h };
        for (let i = 0; i < blocs.length; i++) {
          const a = R(blocs[i]);
          const nomA = blocs[i].dataset.bloc;
          if (!blocs[i].classList.contains('transitoire') && inter(a, P) > 0) pb.push(`cache le perso : ${nomA}`);
          if (!blocs[i].hasAttribute('data-hors-bord') && (a.left < bord - 0.5 || a.top < bord - 0.5 || a.right > W - bord + 0.5 || a.bottom > H - bord + 0.5)) pb.push(`hors zone sûre : ${nomA} [${a.left|0},${a.top|0},${a.right|0},${a.bottom|0}]`);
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
        let petit = 1e9;
        for (const e of document.querySelectorAll('.hud *')) {
          if ([...e.childNodes].some((c) => c.nodeType === 3 && c.textContent.trim()) && getComputedStyle(e).display !== 'none' && e.offsetParent !== null) petit = Math.min(petit, parseFloat(getComputedStyle(e).fontSize));
        }
        return { opaque: +(100 * op / n).toFixed(1), translucide: +(100 * tr / n).toFixed(1), arene: +(100 - 100 * op / n).toFixed(1), plusPetitTexte: petit, pb };
      }, { perso: PERSO[w], bord: 24 * (h / 412) });
      bilan[nom] = r;
      if (r.pb.length) echecs++;
      console.log(nom, `opaque ${r.opaque} %`, `translucide ${r.translucide} %`, `arène visible ${r.arene} %`, `texte min ${r.plusPetitTexte}px`, r.pb.length ? '\n  ' + r.pb.join('\n  ') : 'OK');
      await page.close();
    }
  }
}
const pl = await browser.newPage({ viewport: { width: 1920, height: 760 }, deviceScaleFactor: 1 });
await pl.goto(pathToFileURL(join(DIR, 'planche.html')).href);
await pl.evaluate(async (m) => {
  await document.fonts.ready;
  for (const k of ['A', 'B', 'C']) document.getElementById('m' + k).textContent = `arène visible ${m[k + '-915'].arene} % en 915 · ${m[k + '-640'].arene} % en 640`;
}, bilan);
await pl.waitForTimeout(300);
await pl.screenshot({ path: join(DIR, 'planche.png'), fullPage: true });
await browser.close();
writeFileSync(join(DIR, 'captures', 'mesures.json'), JSON.stringify(bilan, null, 2));
console.log(echecs ? `${echecs} capture(s) avec défauts` : 'Toutes les captures passent les contrôles');
process.exitCode = echecs ? 1 : 0;
