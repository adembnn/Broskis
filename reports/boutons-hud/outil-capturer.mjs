// Capture les maquettes A3 revues : 5 styles x 2 tailles (915x412, 640x360) x 2 états
// (repos = BRO en charge, pret = super prêt), puis le contrôle de mise en page de l'outil
// d'origine (chevauchements, zone sûre, cibles < 48 px, texte coupé) et la planche comparative.
// Lancer depuis la racine : node reports/boutons-hud/outil-capturer.mjs
import { chromium } from 'playwright';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
const OUT = join(DIR, 'captures');
mkdirSync(OUT, { recursive: true });
const PERSO = { 915: { x: 345, y: 208, w: 140, h: 127 }, 640: { x: 220, y: 185, w: 120, h: 112 } };
const TAILLES = [[915, 412], [640, 360]];
const STYLES = ['a', 'b', 'c', 'd', 'e'];
const ETATS = ['repos', 'pret'];
const browser = await chromium.launch();
const bilan = {};

for (const s of STYLES) {
  for (const [w, h] of TAILLES) {
    for (const e of ETATS) {
      const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
      await page.goto(pathToFileURL(join(DIR, 'maquette.html')).href + `?s=${s}&e=${e}`);
      await page.evaluate(() => document.fonts.ready);
      await page.waitForTimeout(250);
      const nom = `${s}-${w}-${e}`;
      await page.screenshot({ path: join(OUT, `${nom}.png`) });
      const r = await page.evaluate(({ perso, bord }) => {
        const W = innerWidth, H = innerHeight, pas = 2;
        document.querySelectorAll('.transitoire').forEach((el) => (el.style.visibility = 'hidden'));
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
          if (!blocs[i].hasAttribute('data-hors-bord') && (a.left < bord - 0.5 || a.top < bord - 0.5 || a.right > W - bord + 0.5 || a.bottom > H - bord + 0.5)) pb.push(`hors zone sûre : ${nomA} [${a.left | 0},${a.top | 0},${a.right | 0},${a.bottom | 0}]`);
          for (let j = i + 1; j < blocs.length; j++) {
            if (blocs[i].contains(blocs[j]) || blocs[j].contains(blocs[i])) continue;
            // Les blocs data-hors-bord (bulles de %, cible, +9) flottent au-dessus des persos :
            // ils ne sont pas du mobilier d'interface et sont exemptés des collisions, comme les transitoires.
            if (blocs[i].hasAttribute('data-hors-bord') || blocs[j].hasAttribute('data-hors-bord') ||
              blocs[i].classList.contains('transitoire') || blocs[j].classList.contains('transitoire')) continue;
            const s2 = inter(a, R(blocs[j]));
            if (s2 > 4) pb.push(`chevauchement : ${nomA} / ${blocs[j].dataset.bloc} (${s2 | 0} px²)`);
          }
        }
        for (const e of document.querySelectorAll('.btn, .tap, .cbtn')) {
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
      console.log(nom.padEnd(14), `opaque ${r.opaque} %`, `arène ${r.arene} %`, `texte min ${r.plusPetitTexte}px`, r.pb.length ? '\n  ' + r.pb.join('\n  ') : 'OK');
      await page.close();
    }
  }
}
writeFileSync(join(OUT, 'controle.json'), JSON.stringify(bilan, null, 2));

// Planche comparative : une ligne par style, titre Lilita One a gauche, puis 3 vignettes :
// capture 915 au repos entiere, zoom x2 du quart droit au repos, meme zoom en super pret.
const STYLES_NOMS = { a: 'a · Les objets-boutons', b: 'b · Les capsules géantes', c: 'c · Les tampons sur carton', d: 'd · Les boutons d\u2019arcade', e: 'e · Les stickers vinyle épais' };
const fs = await import('node:fs');
const b64 = (f) => fs.readFileSync(join(OUT, f)).toString('base64');
const fontB64 = fs.readFileSync(join(DIR, '../maquettes-hud/assets/lilita-one-latin.woff2')).toString('base64');
// Zoom x2 : moitié droite et basse de la capture, recadrée sans lissage.
async function zoomDroit(f) {
  const p2 = await browser.newPage();
  const b64z = await p2.evaluate(async (b64s) => {
    const img = new Image();
    await new Promise((ok) => { img.onload = ok; img.src = 'data:image/png;base64,' + b64s; });
    const w = img.naturalWidth / 2, h = img.naturalHeight / 2;
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'); g.imageSmoothingEnabled = false;
    g.drawImage(img, img.naturalWidth - w, img.naturalHeight - h, w, h, 0, 0, w, h);
    return c.toDataURL('image/png').split(',')[1];
  }, b64(f));
  await p2.close();
  return b64z;
}
const lignes = [];
for (const s of STYLES) {
  const zr = await zoomDroit(`${s}-915-repos.png`);
  const zp = await zoomDroit(`${s}-915-pret.png`);
  lignes.push(`<div class="l"><h2>${STYLES_NOMS[s]}</h2>
    <img class="plein" src="data:image/png;base64,${b64(`${s}-915-repos.png`)}">
    <img class="zoom" src="data:image/png;base64,${zr}">
    <img class="zoom" src="data:image/png;base64,${zp}"></div>`);
}
const page = await browser.newPage({ viewport: { width: 1920, height: 1400 }, deviceScaleFactor: 1 });
await page.setContent(`<!doctype html><style>
@font-face{font-family:"Lilita One";src:url(data:font/woff2;base64,${fontB64})}
*{box-sizing:border-box}
body{margin:0;background:#C49A6C;padding:24px;font-family:"Lilita One",sans-serif}
.l{display:grid;grid-template-columns:170px 1.02fr 1fr 1fr;gap:14px;align-items:center;margin-bottom:16px}
.l h2{color:#2B1D14;font-size:21px;font-weight:400;margin:0}
.l img{width:100%;display:block;border:4px solid #2B1D14;border-radius:8px}
.l .zoom{image-rendering:pixelated}
</style>${lignes.join('')}`);
await page.screenshot({ path: join(DIR, 'planche-styles.png') });
await browser.close();
const echecs = Object.values(bilan).filter((r) => r.pb.length).length;
console.log(`\n${Object.keys(bilan).length - echecs}/${Object.keys(bilan).length} captures vertes · planche-styles.png`);
