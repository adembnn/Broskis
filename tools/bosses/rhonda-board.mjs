// Planche côte à côte CONCEPT / MOTEUR pour Rink Rat Rhonda (critère de sortie de l'atlas « cel peint ») :
// les vignettes de la planche concept (direction A) à côté des captures du vrai moteur (téléphone 915×412, vue du jeu),
// au même grossissement, + un gros plan à 110 px pour juger « est-ce le même monde ».
// Usage : node tools/bosses/rhonda-board.mjs [dossier moteur actuel] [dossier moteur corrigé]
import { chromium } from 'playwright';
import { readFileSync, existsSync } from 'node:fs';

const [curDir = 'reports/bosses/moteur2/rhonda-cel', fixDir = 'reports/bosses/moteur2/rhonda-cel-fix'] = process.argv.slice(2);
const OUT = 'reports/bosses/final/rhonda/planche-concept-vs-moteur.png';
const b64 = (f) => `data:image/png;base64,${readFileSync(f).toString('base64')}`;
const DESIGN = 'reports/bosses/design/rhonda';
// rectangles (pixels de l'image d'origine) : planche-telephone 1902×2198, planche-ABC 1788×3515
const concept = [
  { src: `${DESIGN}/planche-telephone.png`, r: [34, 133, 914, 411], cap: 'Concept A · vue du jeu, héros à 7,5 m (163 px)' },
  { src: `${DESIGN}/planche-telephone.png`, r: [968, 133, 914, 411], cap: 'Concept A · vue du jeu, héros à 13 m (115 px)' },
  { src: `${DESIGN}/planche-ABC.png`, r: [32, 132, 401, 581], cap: 'Concept A · face' },
];
const engine = [];
for (const [dir, lab] of [[curDir, 'moteur tel quel'], [fixDir, 'moteur, sans émissif d\'équipe']]) {
  if (!existsSync(`${dir}/rtview.json`)) continue;
  for (const v of JSON.parse(readFileSync(`${dir}/rtview.json`, 'utf8'))) {
    engine.push({ src: `${dir}/${v.file}`, r: [0, 0, 1830, 824], cap: `Moteur · ${lab} · héros à ${v.d} m (${v.h} px)` });
    // gros plan centré sur le boss (×2 de l'image = ×4 des px CSS), même cadrage pour les deux
    const s = 2, hh = Math.max(v.h, 60) * 1.5;
    engine.push({ src: `${dir}/${v.file}`, r: [(v.x - hh * 0.9) * s, (v.top - hh * 0.2) * s, hh * 1.8 * s, hh * 1.4 * s], cap: `Gros plan · ${lab} · ${v.d} m` });
  }
}
const cell = (it) => `<figure><canvas data-src="${b64(it.src)}" data-r="${it.r.join(',')}"></canvas><figcaption>${it.cap}</figcaption></figure>`;
const html = `<body style="margin:0;background:#f4ece0;font:15px system-ui;color:#2b1d14">
<h1 style="margin:0;padding:14px 20px;background:#2b1d14;color:#f2b530;font-size:22px">Rhonda · concept (direction A) / vrai moteur, téléphone 915×412</h1>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;padding:14px 20px">${concept.map(cell).join('')}</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:0 20px 20px">${engine.map(cell).join('')}</div>
<style>figure{margin:0}canvas{width:100%;display:block;border:2px solid #2b1d14;background:#000}figcaption{font-size:13px;padding:4px 0}</style>
<script>
window.done = Promise.all([...document.querySelectorAll('canvas')].map((c) => new Promise((ok) => {
  const im = new Image(); im.onload = () => { const [x, y, w, h] = c.dataset.r.split(',').map(Number);
    c.width = 800; c.height = Math.round(800 * h / w); c.getContext('2d').drawImage(im, x, y, w, h, 0, 0, c.width, c.height); ok(); };
  im.src = c.dataset.src; })));
</script></body>`;
const browser = await chromium.launch();
const p = await browser.newPage({ viewport: { width: 1800, height: 1000 } });
await p.setContent(html);
await p.evaluate(() => window.done);
await p.screenshot({ path: OUT, fullPage: true });
await browser.close();
console.log('planche :', OUT);
