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
const rt = (dir) => (existsSync(`${dir}/rtview.json`) ? JSON.parse(readFileSync(`${dir}/rtview.json`, 'utf8')) : []);
const full = [
  { src: `${DESIGN}/planche-telephone.png`, r: [34, 133, 914, 411], cap: 'CONCEPT A · vue du jeu, héros à 7,5 m (boss 163 px)' },
  { src: `${DESIGN}/planche-telephone.png`, r: [968, 133, 914, 411], cap: 'CONCEPT A · vue du jeu, héros à 13 m (boss 115 px)' },
  ...rt(fixDir).map((v) => ({ src: `${fixDir}/${v.file}`, r: [0, 0, 1830, 824], cap: `MOTEUR (émissif d'équipe retiré) · héros à ${v.d} m (boss ${v.h} px)` })),
];
// gros plans : même hauteur de boss à l'écran, pixels du téléphone agrandis sans lissage (ce que voit le joueur)
const crop = (dir, v, lab) => { const s = 2, hh = v.h * 1.25; return { src: `${dir}/${v.file}`, r: [(v.x - hh * 0.5) * s, (v.top - hh * 0.12) * s, hh * s, hh * 1.25 * s], cap: `${lab} · ${v.h} px`, px: 1 }; };
const close = [
  { src: `${DESIGN}/planche-ABC.png`, r: [32, 132, 401, 501], cap: 'CONCEPT A · face' },
  { src: `${DESIGN}/planche-telephone.png`, r: [1378, 140, 130, 162], cap: 'CONCEPT A · 13 m, pixels du téléphone', px: 1 },
  ...rt(curDir).slice(0, 1).map((v) => crop(curDir, v, 'MOTEUR tel quel (émissif d\'équipe bleu)')),
  ...rt(fixDir).slice(0, 1).map((v) => crop(fixDir, v, 'MOTEUR sans émissif d\'équipe')),
];
const cell = (it) => `<figure><canvas data-src="${b64(it.src)}" data-r="${it.r.join(',')}" data-px="${it.px ? 1 : 0}"></canvas><figcaption>${it.cap}</figcaption></figure>`;
const html = `<body style="margin:0;background:#f4ece0;font:15px system-ui;color:#2b1d14">
<h1 style="margin:0;padding:14px 20px;background:#2b1d14;color:#f2b530;font-size:22px">Rhonda · concept (direction A) / vrai moteur, téléphone 915×412</h1>
<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;padding:14px 20px">${full.map(cell).join('')}</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:0 20px 20px;align-items:start">${close.map(cell).join('')}</div>
<style>figure{margin:0}canvas{width:100%;display:block;border:2px solid #2b1d14;background:#000}figcaption{font-size:13px;padding:4px 0}</style>
<script>
window.done = Promise.all([...document.querySelectorAll('canvas')].map((c) => new Promise((ok) => {
  const im = new Image(); im.onload = () => { const [x, y, w, h] = c.dataset.r.split(',').map(Number);
    c.width = 800; c.height = Math.round(800 * h / w); const g = c.getContext('2d'); g.imageSmoothingEnabled = c.dataset.px !== '1';
    g.drawImage(im, x, y, w, h, 0, 0, c.width, c.height); ok(); };
  im.src = c.dataset.src; })));
</script></body>`;
const browser = await chromium.launch();
const p = await browser.newPage({ viewport: { width: 1800, height: 1000 } });
await p.setContent(html);
await p.evaluate(() => window.done);
await p.screenshot({ path: OUT, fullPage: true });
await browser.close();
console.log('planche :', OUT);
