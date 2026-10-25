// Capture la variante e1 finale du HUD A3 : 2 modes (noms=1 « Avec noms », noms=0 « Objet seul »)
// x 4 situations (repos, ramassage, boss, super prêt) x 2 tailles (915x412, 640x360)
// = 16 captures dans captures-e1-final/, le même contrôle de mise en page que
// outil-capturer-e.mjs (relu depuis outil-capturer.mjs), puis planche-e1-final.png :
// 2 lignes, 4 colonnes de captures 915 avec étiquettes de situation en français.
// Lancer depuis la racine : node reports/boutons-hud/outil-capturer-e1-final.mjs
import { chromium } from 'playwright';
import { writeFileSync, readFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
const OUT = join(DIR, 'captures-e1-final');
mkdirSync(OUT, { recursive: true });
const PERSO = { 915: { x: 345, y: 208, w: 140, h: 127 }, 640: { x: 220, y: 185, w: 120, h: 112 } };
const TAILLES = [[915, 412], [640, 360]];
const MODES = ['noms', 'objet'];            // noms → ?noms=1, objet → ?noms=0
const SITUATIONS = ['repos', 'ramassage', 'boss', 'pret'];

// Contrôle d'origine, extrait de outil-capturer.mjs sans modification.
const srcOrig = readFileSync(join(DIR, 'outil-capturer.mjs'), 'utf8');
const m = srcOrig.match(/const r = await page\.evaluate\((\(\{ perso, bord \}\) => \{[\s\S]*?\n {6}\}), \{ perso: PERSO\[w\], bord: 24 \* \(h \/ 412\) \}\);/);
if (!m) throw new Error('contrôle introuvable dans outil-capturer.mjs');
const controle = new Function('return ' + m[1])();

const browser = await chromium.launch();
const bilan = {};
try {
  for (const mode of MODES) for (const [w, h] of TAILLES) for (const s of SITUATIONS) {
    const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await page.goto(pathToFileURL(join(DIR, 'maquette-e1-final.html')).href + `?noms=${mode === 'noms' ? 1 : 0}&sit=${s}`);
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => Promise.all([...document.images].map((i) => i.complete || new Promise((ok) => { i.onload = i.onerror = ok; }))));
    await page.waitForTimeout(250);
    const nom = `${mode}-${w}-${s}`;
    await page.screenshot({ path: join(OUT, `${nom}.png`) });
    const r = await page.evaluate(controle, { perso: PERSO[w], bord: 24 * (h / 412) });
    if (w === 640 && r.plusPetitTexte < 11) r.pb.push(`texte < 11 px : ${r.plusPetitTexte} px`);
    // La barre du boss ne doit toucher ni la liste ni le bandeau : le contrôle générique
    // relève déjà ces chevauchements ; on vérifie en plus qu'elle existe en situation boss.
    if (s === 'boss') {
      const barre = await page.evaluate(() => {
        const b = document.querySelector('.boss-barre').getBoundingClientRect();
        const armes = document.querySelector('.armes').getBoundingClientRect();
        const tete = document.querySelector('.tete').getBoundingClientRect();
        const touche = (a, b2) => Math.max(0, Math.min(a.right, b2.right) - Math.max(a.left, b2.left)) * Math.max(0, Math.min(a.bottom, b2.bottom) - Math.max(a.top, b2.top));
        return { liste: touche(b, armes), bandeau: touche(b, tete) };
      });
      if (barre.liste > 0) r.pb.push(`barre du boss sur la liste (${barre.liste | 0} px²)`);
      if (barre.bandeau > 0) r.pb.push(`barre du boss sur le bandeau (${barre.bandeau | 0} px²)`);
    }
    bilan[nom] = r;
    console.log(nom.padEnd(20), `opaque ${r.opaque} %`, `arène ${r.arene} %`, `texte min ${r.plusPetitTexte}px`, r.pb.length ? '\n  ' + r.pb.join('\n  ') : 'OK');
    await page.close();
  }
  writeFileSync(join(OUT, 'controle.json'), JSON.stringify(bilan, null, 2));

  // Planche : une ligne par mode. Colonne de gauche = titre + légende ;
  // puis 4 captures 915 entières, une par situation, étiquetées en français.
  const NOMS = { noms: ['Avec noms', 'Chaque arme est une étiquette sticker : l’objet déborde à gauche, le nom à droite. Au ramassage, l’arme prise remplace celle en main : l’ancienne s’éjecte, la nouvelle prend la grosse ligne rouge. En boss, la liste passe en compact pour laisser la barre au centre.'],
    objet: ['Objet seul', 'Plus de nom ni de cadre : trois objets découpés, l’arme en main plus grande cerclée de rouge. Le nom n’apparaît qu’une seconde au ramassage (« + STICKY SITUATION »). En boss, même liste compacte sous la barre du boss.'] };
  const LEG = { repos: 'repos', ramassage: 'ramassage', boss: 'boss', pret: 'super prêt' };
  const b64 = (f) => readFileSync(join(OUT, f)).toString('base64');
  const lilita = readFileSync(join(DIR, '../../public/fonts/lilita-one-latin.woff2')).toString('base64');
  const nunito = readFileSync(join(DIR, '../../public/fonts/nunito-latin.woff2')).toString('base64');
  const lignes = MODES.map((mode) => `<div class="l"><div class="g"><h2>${NOMS[mode][0]}</h2><p>${NOMS[mode][1]}</p></div>
    ${SITUATIONS.map((s) => `<div class="z"><span>${LEG[s]}</span><img src="data:image/png;base64,${b64(`${mode}-915-${s}.png`)}"></div>`).join('')}</div>`);
  // Échelle : 2400 = 48 de marges + 4 écarts de 16 + titre (330) + 4 captures entières.
  const k = (2400 - 48 - 64 - 330) / (4 * 915);
  const page = await browser.newPage({ viewport: { width: 2400, height: 400 }, deviceScaleFactor: 1 });
  await page.setContent(`<!doctype html><style>
  @font-face{font-family:"Lilita One";src:url(data:font/woff2;base64,${lilita})}
  @font-face{font-family:"Nunito";src:url(data:font/woff2;base64,${nunito});font-weight:200 1000}
  *{box-sizing:border-box;margin:0}
  body{width:2400px;background:#C49A6C;padding:24px 24px 8px;font-family:"Lilita One",sans-serif;color:#2B1D14}
  .l{display:flex;gap:16px;margin-bottom:18px}
  .g{width:330px;display:flex;flex-direction:column;gap:12px}
  .g h2{font-size:52px;font-weight:400;line-height:1}
  .g p{font:800 21px/1.35 Nunito,sans-serif}
  .z{position:relative;width:${915 * k}px}
  .z img{width:100%;display:block;border:4px solid #2B1D14;border-radius:8px}
  .z span{position:absolute;left:8px;top:8px;z-index:1;background:#2B1D14;color:#F0E9DC;font-size:24px;padding:5px 12px 4px;border-radius:6px}
  </style>${lignes.join('')}`);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: join(DIR, 'planche-e1-final.png'), fullPage: true });
} finally {
  await browser.close();
}
const echecs = Object.values(bilan).filter((r) => r.pb.length).length;
console.log(`\n${Object.keys(bilan).length - echecs}/${Object.keys(bilan).length} captures vertes · planche-e1-final.png`);
process.exit(echecs ? 1 : 0);
