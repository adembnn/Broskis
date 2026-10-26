// Monte la planche du héros (reports/planches-heros/) : 3 pistes A/B/C en lignes,
// chaque ligne = fiche face/dos, 3 tenues, bousculade en combat. Fond kraft #C49A6C.
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const BASE = join(ROOT, 'reports', 'planches-heros');
const conf = JSON.parse(readFileSync(join(BASE, 'prompts.json'), 'utf8'));
const lilita = 'data:font/woff2;base64,' + readFileSync(join(ROOT, 'public/fonts/lilita-one-latin.woff2')).toString('base64');
const nunito = 'data:font/woff2;base64,' + readFileSync(join(ROOT, 'public/fonts/nunito-latin.woff2')).toString('base64');
const img64 = (id) => 'data:image/png;base64,' + readFileSync(join(BASE, 'img', `${id}.png`)).toString('base64');

const PISTES = {
  A: { nom: 'A · The Replacement', idee: 'Le remplaçant flotte dans le costume du blessé. Ses tenues : les costumes des autres lutteurs, scotchés.' },
  B: { nom: 'B · The Local Kid', idee: 'Un ado du coin en sweat, masque en papier imprimé chez Nigel. Ses tenues : le merch bricolé de l’imprimerie.' },
  C: { nom: 'C · The Nightly Gimmick', idee: 'Seul le masque rouge reste. Ses tenues sortent du bac des objets trouvés de chaque salle.' },
};

const CSS = `
  @font-face { font-family:'Lilita One'; src:url(${lilita}) format('woff2'); }
  @font-face { font-family:'Nunito'; src:url(${nunito}) format('woff2'); font-weight:200 1000; }
  * { box-sizing:border-box; }
  body { margin:0; background:#C49A6C; font-family:'Nunito',sans-serif; padding:28px 36px; color:#2B1D14; }
  h1 { font-family:'Lilita One'; font-weight:400; font-size:44px; margin:0 0 18px; }
  h2 { font-family:'Lilita One'; font-weight:400; font-size:32px; margin:0; }
  .piste { margin-bottom:26px; }
  .idee { font-size:18px; font-weight:700; margin:2px 0 10px; }
  .grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; }
  figure { margin:0; }
  img { width:100%; display:block; border:5px solid #2B1D14; border-radius:10px; }
  figcaption { font-size:17px; font-weight:800; padding:4px 2px; }
`;

const lignes = Object.entries(PISTES).map(([k, p]) => {
  const cellules = conf.images.filter((i) => i.planche === k)
    .map((i) => `<figure><img src="${img64(i.id)}"><figcaption>${i.titre}</figcaption></figure>`).join('');
  return `<section class="piste"><h2>${p.nom}</h2><p class="idee">${p.idee}</p><div class="grid">${cellules}</div></section>`;
}).join('');

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1600 } });
await page.setContent(`<!doctype html><meta charset="utf-8"><style>${CSS}</style>
  <h1>BROSKIS · Un seul héros qui change de tenue : 3 pistes</h1>${lignes}`);
await page.evaluate(() => document.fonts.ready);
const h = await page.evaluate(() => Math.ceil(document.body.scrollHeight + 28));
await page.setViewportSize({ width: 1920, height: h });
await page.screenshot({ path: join(BASE, 'planche-heros.png') });
console.log('planche-heros.png');
await browser.close();
