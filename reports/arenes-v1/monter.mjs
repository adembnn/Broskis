// Monte les planches d'arènes #13 : 2 chapitres, une ligne par candidate
// (3 étapes de démolition : début → ça cède → fin).
// Lancer depuis la racine : node reports/arenes-v1/monter.mjs
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
const CH1 = [
  ['O1-gym', 'O1 · Millbrook High School Gym', 'Les gradins se replient vers le ring par crans et les planches tombent dans le vide sanitaire.'],
  ['O2-banquet', 'O2 · Jolly Roger Banquet Hall', 'Les tables pliantes se referment une à une et la proue du galion s\'écrase sur un coin.'],
  ['O3-ice', 'O3 · Gullet Ice Barn', 'La surfaceuse rend la glace miroir : qui sort du ring glisse jusqu\'aux bandes, puis le ring se casse en radeaux.'],
];
const CH2 = [
  ['U1-lac', 'U1 · Lac gelé du concours de pêche', 'La glace se fend en plaques qui dérivent et coulent ; on saute de plaque en plaque.'],
  ['U2-casse', 'U2 · La casse auto', 'La grue aimantée enlève les piles de voitures une à une, la presse mange la dernière rangée.'],
  ['U3-foin', 'U3 · Le convoi de foin', 'Les bottes de foin tombent sur la route et la dernière remorque se détache.'],
  ['U4-cine', 'U4 · L\'échafaudage du ciné-parc', 'Les planches de l\'échafaudage cèdent derrière l\'écran ; vos ombres géantes se battent sur la toile.'],
  ['U5-manege', 'U5 · Le manège qu\'on démonte', 'Le plateau du manège tourne pendant que l\'équipe en démonte des parts.'],
];
const ETAPES = ['début', 'ça cède', 'fin'];
const W = 1520, FW = 460;

const b64 = (f) => readFileSync(join(DIR, 'img', f + '.png')).toString('base64');
const lilita = readFileSync(join(DIR, '../../public/fonts/lilita-one-latin.woff2')).toString('base64');
const nunito = readFileSync(join(DIR, '../../public/fonts/nunito-latin.woff2')).toString('base64');

const ligne = ([id, titre, desc]) => `
  <section>
    <h3>${titre}</h3><p class="desc">${desc}</p>
    <div class="g">${ETAPES.map((e, i) => `<div class="z"><span>${e}</span><img src="data:image/png;base64,${b64(`${id}-${i + 1}`)}"></div>`).join('')}</div>
  </section>`;

const browser = await chromium.launch();
try {
  for (const [nom, titre, lignes] of [
    ['planche-ch1-officiel.png', 'Chapitre 1 · soirée officielle (avec ring)', CH1],
    ['planche-ch2-clandestin.png', 'Chapitre 2 · combat clandestin (sans ring)', CH2],
  ]) {
    const page = await browser.newPage({ viewport: { width: W, height: 400 }, deviceScaleFactor: 1 });
    await page.setContent(`<!doctype html><style>
    @font-face{font-family:"Lilita One";src:url(data:font/woff2;base64,${lilita})}
    @font-face{font-family:"Nunito";src:url(data:font/woff2;base64,${nunito});font-weight:200 1000}
    *{box-sizing:border-box;margin:0}
    body{width:${W}px;background:#C49A6C;padding:30px 30px 8px;font-family:"Lilita One",sans-serif;color:#2B1D14}
    h1{font-size:54px;font-weight:400;margin-bottom:24px}
    section{margin-bottom:26px}
    h3{font-size:34px;font-weight:400}
    .desc{font:800 18px/1.3 Nunito,sans-serif;margin:5px 0 10px}
    .g{display:grid;grid-template-columns:repeat(3,${FW}px);gap:14px}
    .z{position:relative;width:${FW}px}
    .z img{width:100%;display:block;border:4px solid #2B1D14;border-radius:10px}
    .z span{position:absolute;left:10px;top:10px;z-index:1;background:#2B1D14;color:#F0E9DC;font-size:24px;padding:6px 14px 5px;border-radius:8px}
    </style><h1>${titre}</h1>${lignes.map(ligne).join('')}`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: join(DIR, nom), fullPage: true });
    console.log('planche', nom);
    await page.close();
  }
} finally {
  await browser.close();
}
