// Capture les variantes e1, e2, e3 du HUD A3 en style e : 2 tailles (915x412, 640x360) x 4 situations
// (repos, parade imminente, ramassage, super prêt) = 24 captures dans captures-e/, puis planche-e.png.
// Le contrôle de mise en page est celui de outil-capturer.mjs, relu dans son source et exécuté tel quel
// (chevauchements, zone sûre, perso caché, cibles < 48 px, texte coupé), plus le texte < 11 px à 640.
// Lancer depuis la racine : node reports/boutons-hud/outil-capturer-e.mjs
import { chromium } from 'playwright';
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
const OUT = join(DIR, 'captures-e');
mkdirSync(OUT, { recursive: true });
const PERSO = { 915: { x: 345, y: 208, w: 140, h: 127 }, 640: { x: 220, y: 185, w: 120, h: 112 } };
const TAILLES = [[915, 412], [640, 360]];
const VARIANTES = ['e1', 'e2', 'e3'];
const SITUATIONS = ['repos', 'parade', 'ramassage', 'pret'];

// Contrôle d'origine, extrait de outil-capturer.mjs sans modification.
const srcOrig = readFileSync(join(DIR, 'outil-capturer.mjs'), 'utf8');
const m = srcOrig.match(/const r = await page\.evaluate\((\(\{ perso, bord \}\) => \{[\s\S]*?\n {6}\}), \{ perso: PERSO\[w\], bord: 24 \* \(h \/ 412\) \}\);/);
if (!m) throw new Error('contrôle introuvable dans outil-capturer.mjs');
const controle = new Function('return ' + m[1])();

const browser = await chromium.launch();
const bilan = {};
try {
  for (const v of VARIANTES) for (const [w, h] of TAILLES) for (const s of SITUATIONS) {
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await page.goto(pathToFileURL(join(DIR, 'maquette-e.html')).href + `?v=${v}&sit=${s}`);
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => Promise.all([...document.images].map((i) => i.complete || new Promise((ok) => { i.onload = i.onerror = ok; }))));
    await page.waitForTimeout(250);
    const nom = `${v}-${w}-${s}`;
    await page.screenshot({ path: join(OUT, `${nom}.png`) });
    const r = await page.evaluate(controle, { perso: PERSO[w], bord: 24 * (h / 412) });
    if (w === 640 && r.plusPetitTexte < 11) r.pb.push(`texte < 11 px : ${r.plusPetitTexte} px`);
    bilan[nom] = r;
    console.log(nom.padEnd(18), `opaque ${r.opaque} %`, `arène ${r.arene} %`, `texte min ${r.plusPetitTexte}px`, r.pb.length ? '\n  ' + r.pb.join('\n  ') : 'OK');
    await page.close();
  }
  writeFileSync(join(OUT, 'controle.json'), JSON.stringify(bilan, null, 2));

  // Planche : une ligne par variante. Colonne de gauche = titre + écran entier au repos ;
  // puis 4 vignettes zoom x2 (par rapport à l'écran entier) du tiers droit, une par situation.
  const NOMS = { e1: ['e1 · Tout en stickers', 'Bandeau, bulles de %, liste et boutons parlent sticker : marge vinyle de 3 u, ombre dure d’encre en bas à droite, chacun penché autrement. Chaque arme est une étiquette dont l’objet déborde à gauche.'],
    e2: ['e2 · Les objets seuls', 'La liste n’est plus que les objets découpés, sans cadre, le nom sur une bande de scotch de masquage. L’arme en main est 1,4 fois plus grande, penchée, un coin décollé ; les autres restent à plat.'],
    e3: ['e3 · Stickers qui vivent', 'Base e1, les états par la physique : appuyé, écrasé à 92 % (SAUT au ramassage) ; prêt, BRO saute à 115 % ; en recharge, coin décollé et grisé ; parade, BLOCK à 125 % sous des rayures qui défilent.'] };
  const LEG = { repos: 'repos · BRO à 60 %', parade: 'parade imminente', ramassage: 'ramassage', pret: 'super prêt' };
  const b64 = (f) => readFileSync(join(OUT, f)).toString('base64');
  const lilita = readFileSync(join(DIR, '../../public/fonts/lilita-one-latin.woff2')).toString('base64');
  const nunito = readFileSync(join(DIR, '../../public/fonts/nunito-latin.woff2')).toString('base64');
  const lignes = VARIANTES.map((v) => `<div class="l"><div class="g"><h2>${NOMS[v][0]}</h2><p>${NOMS[v][1]}</p>
    <img class="plein" src="data:image/png;base64,${b64(`${v}-915-repos.png`)}"></div>
    ${SITUATIONS.map((s) => `<div class="z"><span>${LEG[s]}</span><img src="data:image/png;base64,${b64(`${v}-915-${s}.png`)}"></div>`).join('')}</div>`);
  // Échelle : 1920 = 48 de marges + 4 écarts de 16 + écran entier (915 k) + 4 tiers droits zoomés (4 x 305 x 2k).
  const k = (1920 - 48 - 64) / (915 + 4 * 305 * 2);
  const page = await browser.newPage({ viewport: { width: 1920, height: 400 }, deviceScaleFactor: 1 });
  await page.setContent(`<!doctype html><style>
  @font-face{font-family:"Lilita One";src:url(data:font/woff2;base64,${lilita})}
  @font-face{font-family:"Nunito";src:url(data:font/woff2;base64,${nunito});font-weight:200 1000}
  *{box-sizing:border-box;margin:0}
  body{width:1920px;background:#C49A6C;padding:24px 24px 8px;font-family:"Lilita One",sans-serif;color:#2B1D14}
  .l{display:flex;gap:16px;margin-bottom:16px}
  .g{width:${915 * k}px;display:flex;flex-direction:column;justify-content:space-between;gap:10px}
  .g h2{font-size:46px;font-weight:400;line-height:1}
  .g p{font:800 20px/1.3 Nunito,sans-serif}
  .g img{width:100%;display:block;border:4px solid #2B1D14;border-radius:8px}
  .z{position:relative;width:${305 * 2 * k}px;height:${412 * 2 * k}px;border:4px solid #2B1D14;border-radius:8px;overflow:hidden}
  .z img{position:absolute;right:0;top:0;height:100%;width:auto;image-rendering:pixelated}
  .z span{position:absolute;left:6px;bottom:6px;z-index:1;background:#2B1D14;color:#F0E9DC;font-size:19px;padding:4px 9px 3px;border-radius:6px}
  </style>${lignes.join('')}`);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: join(DIR, 'planche-e.png'), fullPage: true });
} finally {
  await browser.close();
}
const echecs = Object.values(bilan).filter((r) => r.pb.length).length;
console.log(`\n${Object.keys(bilan).length - echecs}/${Object.keys(bilan).length} captures vertes · planche-e.png`);
process.exit(echecs ? 1 : 0);
