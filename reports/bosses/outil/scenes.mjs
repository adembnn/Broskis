// Planches "en contexte" des boss du chapitre 1 (fiche #16) : le combat sur écran de téléphone (alerte lisible ?)
// et les affiches + la mise en scène de l'entrée. Usage : node reports/bosses/outil/scenes.mjs
// RIEN DE VISUEL N'EST RETENU : décor, HUD et boss sont de principe.
import { chromium } from 'file:///C:/Users/Adem/Broskis/node_modules/playwright/index.mjs';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import persos, { bro, O } from './persos.mjs';

const DIR = join(import.meta.dirname, '..');
const FONTS = `
@font-face { font-family: "Lilita One"; src: url(../maquettes-hud/assets/lilita-one-latin.woff2) format("woff2"); }
@font-face { font-family: "Nunito"; src: url(../maquettes-hud/assets/nunito-latin.woff2) format("woff2"); font-weight: 200 1000; }`;

// ---------- décor : le gymnase en vue de combat (téléphone 832×384) ----------
const fans = () => {
  let s = '';
  const cols = ['#E8503A', '#3F8F4F', '#F2C230', '#7B4FB0', '#F4F1EA', '#E8503A', '#3F6FD1'];
  for (let row = 0; row < 2; row++) for (let i = 0; i < 36; i++) {
    const x = 14 + i * 23 + (row ? 11 : 0), y = 104 + row * 20;
    s += `<rect x="${x - 7}" y="${y + 6}" width="14" height="13" rx="2" fill="${cols[(i * 3 + row) % cols.length]}" stroke="${O}" stroke-width="1.6"/>
    <circle cx="${x}" cy="${y}" r="7" fill="#FFD0A1" stroke="${O}" stroke-width="1.6"/><circle cx="${x - 2.4}" cy="${y - 1}" r="1" fill="${O}"/><circle cx="${x + 2.4}" cy="${y - 1}" r="1" fill="${O}"/>`;
  }
  return s;
};
const decor = (dim = 0) => `
  <rect width="832" height="384" fill="#A45A43"/>
  <rect width="832" height="70" fill="#7A3A2C"/>
  ${[60, 200, 340, 480, 620, 760].map((x) => `<rect x="${x}" y="14" width="46" height="34" rx="3" fill="#4B72C4" stroke="${O}" stroke-width="3"/><path d="M${x + 23} 14V48M${x} 31H${x + 46}" stroke="${O}" stroke-width="2"/>`).join('')}
  ${[...Array(16)].map((_, i) => `<path d="M${i * 54 + 6} 62 l16 0 l-8 18 Z" fill="${['#E8503A', '#F4F1EA', '#F2C230', '#3F6FD1'][i % 4]}" stroke="${O}" stroke-width="2"/>`).join('')}
  <rect x="660" y="30" width="110" height="46" rx="6" fill="#2B2B33" stroke="${O}" stroke-width="3"/>
  <rect x="676" y="42" width="12" height="22" fill="#E8503A"/><rect x="694" y="42" width="12" height="22" fill="#E8503A"/><rect x="724" y="42" width="12" height="22" fill="#F2C230"/><rect x="742" y="42" width="12" height="22" fill="#F2C230"/>
  <rect y="116" width="832" height="82" fill="#8B5E3C"/>
  ${fans()}
  <rect y="196" width="832" height="188" fill="#D9A15F"/>
  <polygon points="-20,384 852,384 806,214 26,214" fill="#FDF3E0" stroke="${O}" stroke-width="4"/>
  <polygon points="26,214 806,214 812,224 20,224" fill="#2E4E99" stroke="${O}" stroke-width="3"/>
  <polygon points="416,246 428,282 464,282 436,302 446,336 416,316 386,336 396,302 368,282 404,282" fill="#E8503A" opacity=".9" transform="translate(0 6) scale(1 .62) translate(0 120)"/>
  ${[150, 166, 182].map((y, i) => `<line x1="34" y1="${y}" x2="798" y2="${y}" stroke="${['#E8503A', '#F4F1EA', '#3F6FD1'][i]}" stroke-width="6" stroke-linecap="round"/><line x1="34" y1="${y}" x2="798" y2="${y}" stroke="${O}" stroke-width="1.4" opacity=".6"/>`).join('')}
  <rect x="22" y="128" width="16" height="92" rx="6" fill="#8E96A3" stroke="${O}" stroke-width="3.5"/><rect x="794" y="128" width="16" height="92" rx="6" fill="#8E96A3" stroke="${O}" stroke-width="3.5"/>
  <path d="M30 150 L-6 300 M30 166 L-12 322 M30 182 L-18 345" stroke="#E8503A" stroke-width="6" fill="none" stroke-linecap="round" opacity=".95"/>
  ${dim ? `<rect width="832" height="384" fill="#0B0710" opacity="${dim}"/>` : ''}`;

const place = (key, gx, gy, s = 0.78, lift = 0) =>
  `<g transform="translate(${gx - 120 * s} ${gy - 285 * s - lift}) scale(${s})" style="font-family:'Lilita One'">${persos[key]()}</g>`;
const hero = (gx, gy, s = 0.78) => `<g transform="translate(${gx - 120 * s} ${gy - 285 * s}) scale(${s})">${bro(120)}</g>`;
const shadowAt = (gx, gy, rx) => `<ellipse cx="${gx}" cy="${gy}" rx="${rx}" ry="${rx * 0.2}" fill="${O}" opacity=".22"/>`;

const hud = (nom, pct, notches) => `
  <g style="font-family:'Lilita One'">
    <rect x="286" y="8" width="260" height="38" rx="12" fill="#1a120c" opacity=".78" stroke="#000" stroke-width="3"/>
    <text x="416" y="26" text-anchor="middle" font-size="15" fill="#F7C325" stroke="${O}" stroke-width="3" paint-order="stroke" letter-spacing=".04em">${nom}</text>
    <rect x="300" y="31" width="232" height="9" rx="4.5" fill="#3A2A20"/>
    <rect x="300" y="31" width="${232 * pct}" height="9" rx="4.5" fill="#E8503A"/>
    ${notches.map((n) => `<rect x="${300 + 232 * n - 1.5}" y="28" width="3" height="15" fill="#F4F1EA" stroke="${O}" stroke-width="1"/>`).join('')}
    <circle cx="30" cy="30" r="17" fill="#fff" opacity=".55" stroke="${O}" stroke-width="3"/><rect x="24" y="22" width="4.5" height="16" fill="${O}"/><rect x="32" y="22" width="4.5" height="16" fill="${O}"/>
    <circle cx="790" cy="50" r="15" fill="#fff" opacity=".6" stroke="${O}" stroke-width="2.5"/><circle cx="752" cy="50" r="11" fill="#fff" opacity=".5" stroke="${O}" stroke-width="2.5"/><circle cx="722" cy="50" r="11" fill="#fff" opacity=".5" stroke="${O}" stroke-width="2.5"/>
    <circle cx="70" cy="318" r="44" fill="#fff" opacity=".22" stroke="${O}" stroke-width="3" /><circle cx="70" cy="318" r="18" fill="#fff" opacity=".45" stroke="${O}" stroke-width="3"/>
    <circle cx="756" cy="312" r="40" fill="#E8503A" opacity=".85" stroke="${O}" stroke-width="4"/><text x="756" y="319" text-anchor="middle" font-size="19" fill="#fff" stroke="${O}" stroke-width="3" paint-order="stroke">FIRE</text>
    <circle cx="690" cy="348" r="22" fill="#3F6FD1" opacity=".7" stroke="${O}" stroke-width="3"/><circle cx="800" cy="250" r="22" fill="#F2C230" opacity=".7" stroke="${O}" stroke-width="3"/>
  </g>`;

const frame = (inner) => `<svg viewBox="0 0 832 384" width="832" height="384" xmlns="http://www.w3.org/2000/svg" style="border-radius:16px;display:block">${inner}</svg>`;

// Les 3 combats : une seule alerte à l'écran (règle R9), au moment où elle est la plus lisible.
const spiral = (cx, cy) => [0, 1, 2, 3].map((i) => {
  const a = (i * Math.PI) / 2 + 0.5;
  const x1 = cx + Math.cos(a) * 190, y1 = cy + Math.sin(a) * 46, x2 = cx + Math.cos(a + 0.9) * 78, y2 = cy + Math.sin(a + 0.9) * 19;
  return `<path d="M${x1} ${y1} Q${cx + Math.cos(a + .5) * 150} ${cy + Math.sin(a + .5) * 40} ${x2} ${y2}" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-dasharray="2 9" opacity=".95"/>`;
}).join('');

const COMBAT = [
  { k: 'bill', titre: 'A · Big Bill Tornado : l\'aspiration (Airplane Spin)',
    note: 'L\'alerte est un grand disque bleu au sol autour de lui, plus des traits qui convergent. Les objets lâchés (cône, ballon) sont happés. On lit la zone, pas besoin de lire le boss.',
    scene: () => `${decor()}${shadowAt(560, 322, 52)}
      <ellipse cx="560" cy="318" rx="215" ry="50" fill="#6FA8F0" opacity=".34" stroke="#3F6FD1" stroke-width="4" stroke-dasharray="12 9"/>
      ${spiral(560, 318)}
      <g transform="translate(618 290) scale(.7)"><circle r="14" fill="#F08A2D" stroke="${O}" stroke-width="4"/><path d="M-14 0H14M0 -14V14" stroke="${O}" stroke-width="2.5"/></g>
      <g transform="translate(470 330) scale(.8)"><path d="M-10 12 L0 -14 L10 12Z" fill="#F08A2D" stroke="${O}" stroke-width="4"/></g>
      ${place('bill', 560, 322)}${hero(215, 338)}
      ${hud('BIG BILL TORNADO', 0.72, [0.6, 0.25])}` },
  { k: 'maximilian', titre: 'B · Mr. Maximilian : le tir en cloche',
    note: 'Le haut lance, le bas reste planté : la lecture est dans l\'ombre rouge au sol, sous tes pieds. Le coat plissé vers l\'avant annoncerait la charge à la place, jamais les deux.',
    scene: () => `${decor()}${shadowAt(580, 326, 50)}
      <path d="M560 160 Q420 40 262 318" stroke="#fff" stroke-width="5" fill="none" stroke-dasharray="3 11" stroke-linecap="round" opacity=".9"/>
      <ellipse cx="262" cy="338" rx="62" ry="19" fill="#E8503A" opacity=".42" stroke="#D2402F" stroke-width="4" stroke-dasharray="10 8"/>
      <path d="M262 326 L262 350 M248 338 L276 338" stroke="#D2402F" stroke-width="3.5"/>
      ${place('maximilian', 580, 326, 0.8)}${hero(262, 338)}
      ${hud('MR. MAXIMILIAN', 0.88, [0.5])}` },
  { k: 'gary', titre: 'C · Gary the Muskrat : le plongeon (Belly Flop)',
    note: 'Gary est en l\'air : son ombre ronde grandit sur toi, c\'est elle l\'alerte. Il atterrit au bout de 1,2 s ; en dessous de 50 % la tête saute et il est plus petit, plus vif.',
    scene: () => `${decor()}
      <ellipse cx="470" cy="340" rx="125" ry="33" fill="${O}" opacity=".4"/>
      <ellipse cx="470" cy="340" rx="125" ry="33" fill="none" stroke="#E8503A" stroke-width="4" stroke-dasharray="10 8"/>
      ${place('gary', 470, 262, 0.66, 62)}
      ${hero(470, 346)}
      <path d="M370 150 l-24 36 M590 170 l22 30" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8"/>
      ${hud('GARY THE MUSKRAT', 0.64, [0.5, 0.25])}` },
];

const combatPage = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>${FONTS}
* { box-sizing: border-box; margin: 0; }
body { background: #1a120c; font-family: Nunito, sans-serif; padding: 28px; width: 1200px; color: #F0E9DC; }
h1 { font: 400 38px "Lilita One"; color: #F7C325; }
.sous { font-size: 16px; font-weight: 700; margin: 6px 0 22px; line-height: 1.35; }
.mention { display: inline-block; background: #F7C325; color: #2B1D14; font-weight: 900; padding: 3px 10px; border-radius: 6px; margin-right: 8px; }
.bloc { margin-bottom: 26px; }
h2 { font: 400 26px "Lilita One"; color: #F7C325; margin-bottom: 4px; }
.row { display: flex; gap: 18px; align-items: flex-start; }
.row svg { border: 5px solid #000; border-radius: 18px; }
.note { width: 270px; font-size: 15px; font-weight: 700; line-height: 1.38; }
.note b { color: #F7C325; }
</style></head><body>
<h1>Chapitre 1 · le duel de boss sur un écran de téléphone</h1>
<div class="sous"><span class="mention">Maquettes de principe · rien de visuel n'est retenu</span>Écran paysage 832×384, ring du gymnase, boss et héros à l'échelle de la planche de casting. Une seule alerte à l'écran à la fois. Le HUD (barre du boss en haut au centre, encoches de phase) est un placeholder.</div>
${COMBAT.map((c) => `<div class="bloc"><h2>${c.titre}</h2><div class="row">${frame(c.scene())}<div class="note">${c.note}</div></div></div>`).join('')}
</body></html>`;

// ---------- affiches ----------
const poster = (c) => `
<div class="aff" style="--rot:${c.rot}deg">
  <div class="tape t1"></div><div class="tape t2"></div>
  <div class="pre">CRANKSHAFT FAMILY WRESTLING PRESENTS</div>
  <div class="gros">${c.titre}</div>
  <div class="art">${c.art}</div>
  <div class="vs">VS.</div>
  <div class="nom">${c.nom}</div>
  <div class="slogan">${c.slogan}</div>
  <div class="petit">${c.petit}</div>
</div>`;

const art = (k) => `<svg viewBox="0 0 300 300" width="250" height="250" style="font-family:'Lilita One'">${persos[k]()}</svg>`;
const POSTERS = [
  { rot: -2.2, titre: 'ONE NIGHT ONLY', art: art('bill'), nom: 'BROSKY', slogan: 'The Tornado comes to Millbrook!', petit: 'Millbrook High School Gym · Tuesday · Doors 6:30 · Fire code 112 · Expected: 14' },
  { rot: 1.6, titre: 'THE MYSTERIOUS MR. MAXIMILIAN', art: art('maximilian'), nom: 'BROSKY', slogan: 'Seven feet. One man. Not two. We checked.', petit: 'Millbrook High School Gym · Tuesday · No refunds · No further questions' },
  { rot: -1.2, titre: 'FREE SHIRTS NIGHT!', art: art('gary'), nom: 'BROSKY', slogan: 'The Muskrat is in the building.', petit: '*Supplies: 3. Lights by Gary (if Gary is available).' },
];

const sceneSeq = (n) => {
  const boss = place('maximilian', 540, 322, 0.8);
  const parts = {
    1: `${decor(0.5)}<g transform="translate(416 196) rotate(-3)"><rect x="-150" y="-150" width="300" height="300" fill="#D7B98A" stroke="${O}" stroke-width="5"/><text y="-96" text-anchor="middle" font-size="24" fill="${O}" font-family="Lilita One">ONE NIGHT ONLY</text><text y="-20" text-anchor="middle" font-size="46" fill="#B3261E" font-family="Lilita One">???</text><text y="40" text-anchor="middle" font-size="20" fill="${O}" font-family="Lilita One">vs. BROSKY</text></g>`,
    2: `${decor(0.55)}<g><rect x="156" y="46" width="250" height="300" fill="#D7B98A" stroke="${O}" stroke-width="5" transform="rotate(-9 280 200) translate(-70 20)"/><rect x="426" y="46" width="250" height="300" fill="#D7B98A" stroke="${O}" stroke-width="5" transform="rotate(8 550 200) translate(70 20)"/></g><g opacity=".92" style="filter:brightness(0)">${boss}</g>`,
    3: `${decor(0.2)}${boss}${hero(215, 338)}<g style="font-family:'Lilita One'"><rect x="226" y="116" width="380" height="74" rx="14" fill="#1a120c" opacity=".85" stroke="#000" stroke-width="3"/><text x="416" y="150" text-anchor="middle" font-size="34" fill="#F7C325" stroke="${O}" stroke-width="5" paint-order="stroke">MR. MAXIMILIAN</text><text x="416" y="178" text-anchor="middle" font-size="16" fill="#F0E9DC">from Millbrook Tire and... somewhere</text></g>`,
    4: `${decor()}${shadowAt(540, 326, 50)}${boss}${hero(215, 338)}${hud('MR. MAXIMILIAN', 1, [0.5])}`,
  };
  return frame(parts[n]);
};
const SEQ = [
  ['1 · L\'affiche', 'Après le 4e combat, Nigel scotche l\'affiche sur tout l\'écran. Le boss est caché sous « ??? », ton nom est mal écrit. 2 s, avec la voix de Nigel.'],
  ['2 · La déchirure', 'L\'affiche se déchire en deux. Dessous, la silhouette noire du boss dans les lumières qui s\'éteignent. « Kill the lights! ... Gary? GARY, THE LIGHTS! »'],
  ['3 · La carte de nom', 'Les lumières reviennent. Nom du boss en gros, un sous-titre qui fait sourire, la cloche. 2 s, pas plus.'],
  ['4 · Le combat', 'Barre du boss en haut au centre, encoches aux seuils de phase. Rejouable en moins de 2 s si tu perds.'],
];

const affPage = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>${FONTS}
* { box-sizing: border-box; margin: 0; }
body { background: #1a120c; font-family: Nunito, sans-serif; padding: 28px; width: 1640px; color: #F0E9DC; }
h1 { font: 400 38px "Lilita One"; color: #F7C325; }
.sous { font-size: 16px; font-weight: 700; margin: 6px 0 22px; line-height: 1.35; max-width: 1500px; }
.mention { display: inline-block; background: #F7C325; color: #2B1D14; font-weight: 900; padding: 3px 10px; border-radius: 6px; margin-right: 8px; }
.affs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 26px; margin-bottom: 30px; }
.aff { position: relative; background: #D7B98A; color: ${O}; border: 5px solid #000; padding: 18px 18px 14px; text-align: center; transform: rotate(var(--rot)); box-shadow: 8px 10px 0 rgba(0,0,0,.5);
  background-image: radial-gradient(rgba(90,60,20,.18) 1px, transparent 1.4px); background-size: 6px 6px; }
.aff .pre { font: 800 12px Nunito; letter-spacing: .12em; }
.aff .gros { font: 400 40px/1 "Lilita One"; color: #B3261E; margin: 6px 0 2px; text-shadow: 2px 2px 0 rgba(43,29,20,.35); min-height: 80px; display: grid; place-items: center; }
.aff .art svg { filter: grayscale(.35) contrast(1.15) sepia(.35); mix-blend-mode: multiply; }
.aff .vs { font: 400 22px "Lilita One"; margin-top: -8px; }
.aff .nom { font: 400 46px "Lilita One"; letter-spacing: .06em; }
.aff .slogan { font: 900 15px Nunito; margin: 4px 0 8px; }
.aff .petit { font: 700 11.5px Nunito; border-top: 3px solid ${O}; padding-top: 6px; }
.tape { position: absolute; width: 90px; height: 26px; background: rgba(240,230,190,.85); border: 2px solid rgba(43,29,20,.3); }
.t1 { top: -14px; left: 14px; transform: rotate(-24deg); } .t2 { top: -14px; right: 14px; transform: rotate(22deg); }
h2 { font: 400 28px "Lilita One"; color: #F7C325; margin: 6px 0 12px; }
.seq { display: grid; grid-template-columns: repeat(2, 1fr); gap: 24px 26px; }
.seq .pas { font-size: 15px; font-weight: 700; line-height: 1.35; }
.seq .pas h3 { font: 400 22px "Lilita One"; color: #F7C325; margin-bottom: 4px; }
.seq svg { width: 100%; height: auto; border: 5px solid #000; border-radius: 16px; margin-bottom: 6px; }
</style></head><body>
<h1>Chapitre 1 · l'affiche du boss et son entrée</h1>
<div class="sous"><span class="mention">Maquettes de principe · rien de visuel n'est retenu</span>Ton nom est mal orthographié (« BROSKY ») au chapitre 1, corrigé au chapitre 2 (décision #10). Les affiches sortent de l'imprimerie de Nigel : kraft, encre, scotch. Ci-dessous, la séquence en 4 temps qui marche pour n'importe quel boss ; l'exemple joue Mr. Maximilian.</div>
<div class="affs">${POSTERS.map(poster).join('')}</div>
<h2>La séquence d'entrée, 4 temps (6 s au total)</h2>
<div class="seq">${SEQ.map(([t, d], i) => `<div class="pas">${sceneSeq(i + 1)}<h3>${t}</h3>${d}</div>`).join('')}</div>
</body></html>`;

const browser = await chromium.launch();
for (const [nom, html, w] of [['planche-ch1-combat', combatPage, 1260], ['planche-ch1-affiches', affPage, 1700]]) {
  const f = join(DIR, `${nom}.html`); // html de travail : supprimé après rendu
  writeFileSync(f, html);
  const p = await browser.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
  await p.goto('file:///' + f.replace(/\\/g, '/'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  await p.screenshot({ path: join(DIR, `${nom}.png`), fullPage: true });
  await p.close();
  console.log(nom);
}
await browser.close();
