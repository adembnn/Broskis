// Capture le storyboard tuto #19 : 3 planches x 6 temps à 915×412 @2x dans captures/ (gitignored),
// puis planche-A/B/C.png (1 ligne de 6 cadres + légende à gauche) et planche-ABC.png (3 lignes).
// Lancer depuis la racine : node reports/tuto/outil-capturer.mjs
import { chromium } from 'playwright';
import { readFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
const OUT = join(DIR, 'captures');
mkdirSync(OUT, { recursive: true });
const PLANCHES = ['A', 'B', 'C'];
const BEATS = ['bouger', 'tirer et charger', 'parer', 'sauter', 'ramasser', 'la bande arrive'];
const IDEES = {
  A: ['Boutons un par un', 'Le HUD démarre nu : seul le joystick. Chaque bouton apparaît au moment où on en a besoin (TIR quand une arme tombe, PARADE au premier tir entrant en slow-mo, SAUT quand le sol craque). La leçon, c’est le moment.'],
  B: ['Pancartes de Nigel', 'HUD complet d’emblée, rien ne flotte sur le combat : dans les gradins, les fans en carton imprimé par Nigel brandissent la pancarte du bon bouton au bon moment, et le bouton pulse en écho.'],
  C: ['Le combat arrangé', 'Le larbin est payé pour te faire gagner : il mime chaque attaque en grand (bras levé, « ! » imprimé, arme posée à tes pieds) et le jeu passe en slow-mo le temps de la bonne réponse. Une leçon par échange.'],
};

const browser = await chromium.launch();
try {
  for (const p of PLANCHES) for (let i = 1; i <= 6; i++) {
    const page = await browser.newPage({ viewport: { width: 915, height: 412 }, deviceScaleFactor: 2 });
    await page.goto(pathToFileURL(join(DIR, 'storyboard.html')).href + `?planche=${p}&image=${i}`);
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => Promise.all([...document.images].map((im) => im.complete || new Promise((ok) => { im.onload = im.onerror = ok; }))));
    await page.waitForTimeout(350);
    await page.screenshot({ path: join(OUT, `${p}-${i}.png`) });
    console.log(`capture ${p}-${i}`);
    await page.close();
  }

  const b64 = (f) => readFileSync(join(OUT, f)).toString('base64');
  const lilita = readFileSync(join(DIR, '../../public/fonts/lilita-one-latin.woff2')).toString('base64');
  const nunito = readFileSync(join(DIR, '../../public/fonts/nunito-latin.woff2')).toString('base64');

  async function planche(planches, W = 2000, fw = 630) {
    const nom = planches.length === 3 ? 'planche-ABC.png' : `planche-${planches[0]}.png`;
    const blocs = planches.map((p) => `<section><h2>${IDEES[p][0]}</h2><p>${IDEES[p][1]}</p>
      <div class="g">${BEATS.map((b, i) => `<div class="z"><span>${b}</span><img src="data:image/png;base64,${b64(`${p}-${i + 1}.png`)}"></div>`).join('')}</div></section>`);
    const page = await browser.newPage({ viewport: { width: W, height: 400 }, deviceScaleFactor: 1 });
    await page.setContent(`<!doctype html><style>
    @font-face{font-family:"Lilita One";src:url(data:font/woff2;base64,${lilita})}
    @font-face{font-family:"Nunito";src:url(data:font/woff2;base64,${nunito});font-weight:200 1000}
    *{box-sizing:border-box;margin:0}
    body{width:${W}px;background:#C49A6C;padding:28px 28px 10px;font-family:"Lilita One",sans-serif;color:#2B1D14}
    section{margin-bottom:26px}
    h2{font-size:44px;font-weight:400;line-height:1}
    p{font:800 ${W > 1800 ? 18 : 15}px/1.3 Nunito,sans-serif;max-width:${W - 60}px;margin:8px 0 14px}
    .g{display:grid;grid-template-columns:repeat(3,${fw}px);gap:14px}
    .z{position:relative;width:${fw}px}
    .z img{width:100%;display:block;border:4px solid #2B1D14;border-radius:8px}
    .z span{position:absolute;left:8px;top:8px;z-index:1;background:#2B1D14;color:#F0E9DC;font-size:${W > 1800 ? 22 : 17}px;padding:5px 12px 4px;border-radius:6px}
    </style>${blocs.join('')}`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: join(DIR, nom), fullPage: true });
    console.log('planche', nom);
    await page.close();
  }
  for (const p of PLANCHES) await planche([p]);          // cadres ~630 px
  await planche(PLANCHES, 1400, 430);                    // cadres ~430 px
} finally {
  await browser.close();
}
