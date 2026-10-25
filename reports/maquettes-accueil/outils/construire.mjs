// Assemble les maquettes autonomes (CSS et symboles en ligne), capture en 915x412 et 1280x720 (x2), puis la planche.
// Lancer depuis C:\Users\Adem\Broskis : node reports/maquettes-accueil/outils/construire.mjs [A B C]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';

const DOSSIER = path.join(process.cwd(), 'reports/maquettes-accueil');
const SRC = path.join(DOSSIER, 'outils/src');
const css = fs.readFileSync(path.join(SRC, 'commun.css'), 'utf8');
const symboles = fs.readFileSync(path.join(SRC, 'symboles.html'), 'utf8');
const script = `<script>
function ajuste(){const u=Math.min(innerHeight/412,innerWidth/915);const s=document.getElementById('scene');
s.style.width=innerWidth/u+'px';s.style.height=innerHeight/u+'px';s.style.transform='scale('+u+')';}
ajuste();addEventListener('resize',ajuste);
</script>`;
const lettres = process.argv.slice(2).length ? process.argv.slice(2) : ['A', 'B', 'C'];
const nav = await chromium.launch();
for (const l of lettres) {
  const brut = fs.readFileSync(path.join(SRC, `${l}.html`), 'utf8');
  const html = brut.replace('<!--COMMUN-->', `<style>\n${css}</style>`).replace('<!--SYMBOLES-->', symboles).replace('<!--AJUSTE-->', script);
  fs.writeFileSync(path.join(DOSSIER, `${l}.html`), html);
  for (const [w, h] of [[915, 412], [1280, 720]]) {
    const p = await nav.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
    await p.goto(pathToFileURL(path.join(DOSSIER, `${l}.html`)).href);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(400);
    await p.screenshot({ path: path.join(DOSSIER, `captures/${l}-${w}.png`) });
    await p.close();
  }
  console.log('capturé', l);
}
if (!['A', 'B', 'C'].every((l) => fs.existsSync(path.join(DOSSIER, `captures/${l}-915.png`)))) { await nav.close(); process.exit(0); }
// Planche : les trois en 915 côte à côte, une ligne de légende chacune.
const legendes = {
  A: 'A · La route : le chemin défile de gauche à droite, JOUER est posé sur ta position.',
  B: 'B · Le quartier : une carte vue d’en haut, ton perso attend sur le prochain combat.',
  C: 'C · Le frigo : chaque victoire colle un aimant, le combat suivant attend dans un sac.',
};
const img = (l) => pathToFileURL(path.join(DOSSIER, `captures/${l}-915.png`)).href;
const planche = `<!doctype html><style>
@font-face{font-family:L;src:url(${pathToFileURL(path.join(DOSSIER, 'img/lilita-one-latin.woff2')).href})}
@font-face{font-family:N;src:url(${pathToFileURL(path.join(DOSSIER, 'img/nunito-latin.woff2')).href});font-weight:200 1000}
body{margin:0;background:#2B1D14;padding:28px;display:flex;gap:24px;font-family:N;font-weight:800;color:#F0E9DC}
figure{margin:0;width:915px}img{width:915px;height:412px;display:block;border-radius:10px}
figcaption{font-size:22px;margin-top:12px}figcaption b{font-family:L;font-weight:400;color:#F7C325;font-size:26px;margin-right:6px}
</style>${['A', 'B', 'C'].map((l) => `<figure><img src="${img(l)}"><figcaption><b>${l}</b>${legendes[l].slice(4)}</figcaption></figure>`).join('')}`;
fs.writeFileSync(path.join(DOSSIER, 'outils/_planche.html'), planche);
const p = await nav.newPage({ viewport: { width: 915 * 3 + 24 * 2 + 56, height: 412 + 56 + 46 }, deviceScaleFactor: 1 });
await p.goto(pathToFileURL(path.join(DOSSIER, 'outils/_planche.html')).href);
await p.evaluate(() => document.fonts.ready);
await p.waitForTimeout(300);
await p.screenshot({ path: path.join(DOSSIER, 'planche.png') });
fs.unlinkSync(path.join(DOSSIER, 'outils/_planche.html'));
await nav.close();
console.log('planche ok');
