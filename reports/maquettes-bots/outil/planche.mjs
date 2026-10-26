// Génère planche.html (3 rendus empilés + bande taille réelle) puis planche.png via Chromium.
import { chromium } from 'playwright';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const DIR = join(import.meta.dirname, '..');
const geo = JSON.parse(readFileSync(join(DIR, 'geo.json'), 'utf8'));
const CAPTIONS = {
  A: 'Chaque type a sa propre silhouette : petit vif penché en avant (Charger), grand fin distant (Shooter), armure massive entre toi et lui (Heavy).',
  B: 'Même modèle (chevalier) partout : seuls la couleur de l\'armure et le sticker au-dessus de la tête changent. Le sticker pulse au moment du télégraphe.',
  C: 'Même modèle, pas de couleur : l\'arme du type portée ×2 fait le signe. Elle flashe jaune au moment du télégraphe.',
};
const TITRES = { A: 'A · La silhouette', B: 'B · Couleur + sticker', C: 'C · L\'arme est le signe' };
const NOMS = { charger: 'Charger', shooter: 'Shooter', heavy: 'Heavy' };
const bloc = (v) => {
  const g = geo[v];
  const DEC = { charger: [0, 0], shooter: [5, -2], heavy: [-4, 0] };
  const lab = (t) => {
    const x = (g[t].tete[0] / 915 * 100) + DEC[t][0], y = (g[t].tete[1] / 412 * 100) + DEC[t][1];
    return `<span class="lab" style="left:${x.toFixed(1)}%;top:${(y - 4).toFixed(1)}%">${NOMS[t]}</span>`;
  };
  const jou = `<span class="lab toi" style="left:${(g.joueur.pieds[0] / 915 * 100).toFixed(1)}%;top:${(g.joueur.pieds[1] / 412 * 100 + 2).toFixed(1)}%">TOI</span>`;
  return `<div class="col"><div class="tag">${TITRES[v]}</div><div class="sous">${CAPTIONS[v]}</div>
  <div class="tel" style="background-image:url(${v}.png)">${lab('charger')}${lab('shooter')}${lab('heavy')}${jou}</div></div>`;
};
const html = `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@font-face { font-family: "Lilita One"; src: url(../maquettes-hud/assets/lilita-one-latin.woff2) format("woff2"); }
@font-face { font-family: "Nunito"; src: url(../maquettes-hud/assets/nunito-latin.woff2) format("woff2"); font-weight: 200 1000; }
* { box-sizing: border-box; margin: 0; }
body { background: #1a120c; font-family: Nunito, sans-serif; padding: 26px; width: 1040px; }
h1 { font: 400 34px "Lilita One"; color: #F7C325; margin-bottom: 4px; }
.note { color: #F0E9DC; font-size: 14px; font-weight: 700; margin-bottom: 18px; }
.col { margin-bottom: 26px; }
.tag { font: 400 26px "Lilita One"; color: #F7C325; margin-bottom: 3px; }
.sous { color: #F0E9DC; font-size: 14px; font-weight: 700; margin-bottom: 8px; }
.tel { position: relative; width: 915px; height: 412px; border-radius: 18px; overflow: hidden; border: 5px solid #000; background: center/cover; }
.lab { position: absolute; transform: translate(-50%, -100%); font: 400 17px "Lilita One"; color: #F7C325;
  -webkit-text-stroke: 4px #2B1D14; paint-order: stroke fill; letter-spacing: .03em; }
.lab.toi { color: #F0E9DC; transform: translate(-50%, 0); }
.strip { display: flex; gap: 18px; margin-top: 8px; }
.strip .t { color: #F0E9DC; font-size: 13px; font-weight: 800; margin-bottom: 5px; }
.strip img { width: 457px; border-radius: 10px; border: 4px solid #000; display: block; }
h2 { font: 400 22px "Lilita One"; color: #F7C325; margin: 6px 0 8px; }
</style></head><body>
<h1>Bande de bots — comment un type se reconnaît</h1>
<div class="note">Catalogue : le télégraphe du Charger ET la ligne de visée du Shooter sont montrés en même temps ; en jeu, un seul télégraphe tourne à la fois.</div>
${bloc('A')}${bloc('B')}${bloc('C')}
<h2>Lisibilité à taille réelle (≈ 50 %)</h2>
<div class="strip">
  <div><div class="t">A · La silhouette</div><img src="A.png"></div>
  <div><div class="t">B · Couleur + sticker</div><img src="B.png"></div>
</div>
<div class="strip" style="margin-top:18px">
  <div><div class="t">C · L'arme est le signe</div><img src="C.png"></div>
</div>
</body></html>`;
writeFileSync(join(DIR, 'planche.html'), html);
const b = await chromium.launch();
const p = await (await b.newContext({ viewport: { width: 1040, height: 100 }, deviceScaleFactor: 1 })).newPage();
await p.goto('file:///' + join(DIR, 'planche.html').replaceAll(String.fromCharCode(92), '/'));
await p.waitForTimeout(1200);
await p.screenshot({ path: join(DIR, 'planche.png'), fullPage: true });
await b.close();
console.log('planche.html + planche.png écrits');
