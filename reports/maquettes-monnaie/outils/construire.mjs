// Planches de monnaie : génère {1..N}.html, capture l'accueil A avec chaque icône, puis chaque planche et la comparaison.
// Lancer depuis C:\Users\Adem\Broskis : node reports/maquettes-monnaie/outils/construire.mjs
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';
import { PISTES } from './pistes.mjs';

// Remplace chaque icône dessinée à la main par l'icône générée correspondante
// (reports/boutons-hud/img/monnaies/<nom>.png), sans rien changer d'autre.
const GENEREES = path.join(process.cwd(), 'reports/boutons-hud/img/monnaies');
for (const p of PISTES) {
  const f = path.join(GENEREES, `${p.nom.toLowerCase()}.png`);
  if (fs.existsSync(f)) p.svg = `<image href="${pathToFileURL(f).href}" x="0" y="0" width="40" height="40"/>`;
}

const DOSSIER = path.join(process.cwd(), 'reports/maquettes-monnaie');
const ACCUEIL = path.join(process.cwd(), 'reports/maquettes-accueil/A.html');
const IMG = '../maquettes-accueil/img/';
const url = (f) => pathToFileURL(f).href;

// Éclats figés : position, taille, rotation, autour de la source (le bot au tapis).
const SOURCE = { x: 420, y: 268 };
const ECLATS = [
  [336, 196, 44, -18], [378, 150, 36, 16], [472, 186, 50, 28], [532, 232, 32, -34], [298, 250, 28, 40],
  [560, 160, 28, 12], [262, 188, 24, -14], [492, 268, 24, 60], [430, 214, 30, -6], [350, 288, 20, 22],
];

function eclats(p) {
  let s = '';
  for (const [x, y, t, r] of ECLATS) {
    const dx = x - SOURCE.x, dy = y - SOURCE.y, n = Math.hypot(dx, dy) || 1;
    const ux = dx / n, uy = dy / n, d0 = t * 0.55, d1 = t * 0.55 + 22;
    s += `<line x1="${x - ux * d0}" y1="${y - uy * d0}" x2="${x - ux * d1}" y2="${y - uy * d1}" />`;
  }
  const traits = `<svg class="traits" viewBox="0 0 600 338">${s}</svg>`;
  const icones = ECLATS.map(([x, y, t, r]) =>
    `<svg class="eclat" style="left:${x - t / 2}px;top:${y - t / 2}px;width:${t}px;height:${t}px;transform:rotate(${r}deg)"><use href="#m"/></svg>`).join('');
  return traits + icones;
}

function planche(p, i) {
  const rare = p.proba < 20;
  return `<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>BROSKIS · Monnaie ${i} · ${p.nom}</title>
<style>
@font-face { font-family: "Lilita One"; src: url(${IMG}lilita-one-latin.woff2) format("woff2"); font-display: block; }
@font-face { font-family: "Nunito"; src: url(${IMG}nunito-latin.woff2) format("woff2"); font-weight: 200 1000; font-display: block; }
:root { --encre:#2B1D14; --vinyle:#F0E9DC; --papier:#F3E3C3; --carton:#C49A6C; --alerte:#F7C325; --lumiere:#FFF6DA;
  --p1:#E0452B; --p1f:#A32A17; --p1c:#F5B4A4; --p2:#2F7DE1; --titre:"Lilita One", sans-serif; --texte:"Nunito", sans-serif; }
* { box-sizing: border-box; }
html, body { margin: 0; width: 1280px; height: 720px; overflow: hidden; }
body { position: relative; font-family: var(--texte); font-weight: 800; color: var(--encre); -webkit-font-smoothing: antialiased;
  background-color: var(--carton); background-image: radial-gradient(circle, rgba(43,29,20,0.14) 1.6px, transparent 2px); background-size: 16px 16px; }
.titre { font-family: var(--titre); font-weight: 400; }
.contour { -webkit-text-stroke: 7px var(--encre); paint-order: stroke fill; }
.abs { position: absolute; }

/* En-tête : nom, raison, probabilité. */
.tete { position: absolute; left: 24px; right: 24px; top: 8px; height: 88px; display: flex; align-items: center; gap: 22px; }
.nom { flex: none; font-size: 64px; line-height: 1.1; color: var(--vinyle); letter-spacing: 0.02em; display: flex; align-items: center; gap: 14px; }
.nom .num { width: 46px; height: 46px; border-radius: 50%; background: var(--encre); color: var(--alerte); font-size: 28px;
  display: grid; place-items: center; -webkit-text-stroke: 0; padding-top: 2px; }
.nom svg { width: 58px; height: 58px; filter: drop-shadow(0 4px 0 rgba(43,29,20,0.45)); }
.pourquoi { flex: 1; font-size: 15px; line-height: 1.28; }
.pourquoi b { font-family: var(--titre); font-weight: 400; font-size: 18px; }
.proba { flex: none; width: 250px; white-space: nowrap; padding: 6px 10px 7px; border: 3px solid ${rare ? 'var(--p1)' : 'rgba(43,29,20,0.6)'};
  color: ${rare ? 'var(--p1f)' : 'var(--encre)'}; border-radius: 8px; transform: rotate(-3deg); background: rgba(243,227,195,0.7);
  display: flex; align-items: center; gap: 10px; }
.proba .v { font-family: var(--titre); font-size: 42px; line-height: 1; }
.proba .l { font-size: 12.5px; line-height: 1.15; white-space: normal; }

/* Écrans 16:9 et étiquettes de scotch. */
.ecran { width: 600px; height: 338px; top: 112px; border: 4px solid var(--encre); border-radius: 14px; overflow: hidden;
  box-shadow: 0 6px 0 rgba(43,29,20,0.55); background: #6E8F95; }
.etiq { top: 100px; z-index: 5; padding: 4px 12px 3px; background: rgba(240,233,220,0.92); font-family: var(--titre); font-size: 17px;
  box-shadow: 0 3px 0 rgba(43,29,20,0.35); clip-path: polygon(2% 0, 100% 6%, 98% 100%, 0 94%); transform: rotate(-2deg); }
.accueil { left: 24px; }
.accueil img { width: 100%; height: 100%; display: block; }

/* Fin de combat. */
.fin { left: 656px; }
.fin .fond { position: absolute; inset: 0; background: url(${IMG}archipel.webp) center 45% / cover; filter: saturate(0.75) brightness(0.62); }
.fin .fond::after { content: ""; position: absolute; inset: 0; background: radial-gradient(ellipse at 70% 55%, rgba(255,246,218,0.38), transparent 55%); }
.fin .sol { position: absolute; left: 0; right: 0; bottom: 0; height: 58px; background: var(--carton);
  background-image: radial-gradient(circle, rgba(43,29,20,0.14) 1.2px, transparent 1.6px); background-size: 12px 12px; border-top: 3px solid var(--encre); }
.fin .victoire { position: absolute; left: 0; right: 0; top: 10px; text-align: center; font-size: 50px; line-height: 1; color: var(--alerte); transform: rotate(-3deg); }
.fin .heros { position: absolute; left: 30px; bottom: 34px; height: 172px; filter: drop-shadow(0 4px 0 rgba(43,29,20,0.5)); }
.fin .ko { position: absolute; left: 372px; top: 206px; width: 92px; transform: rotate(-82deg); filter: brightness(0.85) drop-shadow(0 3px 0 rgba(43,29,20,0.5)); }
.fin .traits { position: absolute; inset: 0; width: 600px; height: 338px; stroke: var(--lumiere); stroke-width: 3.5; stroke-linecap: round; opacity: 0.9; }
.fin .eclat { position: absolute; filter: drop-shadow(0 3px 0 rgba(43,29,20,0.5)); }
.fin .gain { position: absolute; right: 26px; top: 76px; display: flex; align-items: center; gap: 6px; transform: rotate(-4deg); }
.fin .gain svg { width: 74px; height: 74px; filter: drop-shadow(0 4px 0 rgba(43,29,20,0.5)); }
.fin .gain b { font-family: var(--titre); font-weight: 400; font-size: 66px; line-height: 1; color: var(--vinyle); -webkit-text-stroke: 9px var(--encre); paint-order: stroke fill; }
.fin .bourse-mini { position: absolute; left: 12px; top: 12px; height: 34px; display: flex; align-items: center; gap: 5px; padding: 0 12px 0 4px;
  background: var(--encre); border-radius: 17px; color: var(--vinyle); box-shadow: 0 0 0 3px var(--alerte); }
.fin .bourse-mini svg { width: 28px; height: 28px; }
.fin .bourse-mini b { font-family: var(--titre); font-weight: 400; font-size: 19px; }
.fin .arc { position: absolute; left: 0; top: 0; width: 600px; height: 338px; fill: none; stroke: var(--vinyle); stroke-width: 3; stroke-dasharray: 2 9; stroke-linecap: round; }
.fin .vol { position: absolute; left: 118px; top: 46px; width: 30px; height: 30px; transform: rotate(-20deg); filter: drop-shadow(0 3px 0 rgba(43,29,20,0.5)); }
.fin .suite { position: absolute; right: 16px; bottom: 12px; padding: 8px 18px 6px; background: var(--alerte); border: 3px solid var(--encre); border-radius: 14px;
  box-shadow: 0 5px 0 var(--encre); font-family: var(--titre); font-size: 22px; line-height: 1; }
.fin .combat { position: absolute; left: 0; right: 0; top: 62px; text-align: center; font-size: 14px; color: var(--vinyle); text-shadow: 0 2px 0 var(--encre); }

/* Tailles de l'icône. */
.tailles { left: 24px; top: 470px; width: 420px; height: 226px; background: var(--papier); border: 3px solid var(--encre); border-radius: 14px;
  box-shadow: 0 5px 0 rgba(43,29,20,0.45); padding: 14px 18px; }
.tailles .rang { display: flex; align-items: flex-end; gap: 26px; height: 112px; }
.tailles figure { margin: 0; display: grid; justify-items: center; gap: 6px; }
.tailles figcaption { font-size: 12px; line-height: 1; opacity: 0.75; }
.tailles .bas { display: flex; align-items: center; gap: 18px; margin-top: 16px; }
.bourse { height: 62px; display: flex; align-items: center; gap: 10px; padding: 0 22px 0 8px; background: var(--encre); border-radius: 31px;
  color: var(--vinyle); box-shadow: 0 5px 0 rgba(43,29,20,0.35); }
.bourse svg { width: 48px; height: 48px; }
.bourse b { font-family: var(--titre); font-weight: 400; font-size: 34px; line-height: 1; letter-spacing: 0.02em; }
.tailles .note { font-size: 12px; line-height: 1.25; opacity: 0.75; width: 150px; }

/* Fusion. */
.fusion { left: 464px; top: 470px; width: 792px; height: 226px; background: var(--papier); border: 3px solid var(--encre); border-radius: 14px;
  box-shadow: 0 5px 0 rgba(43,29,20,0.45); }
.carte { position: absolute; background: var(--vinyle); border: 3px solid var(--encre); border-radius: 14px; box-shadow: 0 4px 0 var(--encre);
  display: grid; justify-items: center; align-content: start; }
.carte img { width: 92%; margin-top: 8px; }
.carte .n { font-family: var(--titre); font-size: 17px; line-height: 1; margin-top: 4px; }
.carte .lv { position: absolute; left: -8px; top: -10px; padding: 3px 8px 2px; background: var(--encre); color: var(--vinyle); border-radius: 10px;
  font-family: var(--titre); font-size: 15px; }
.carte.c1 { left: 22px; top: 32px; width: 124px; height: 140px; transform: rotate(-4deg); }
.carte.c2 { left: 176px; top: 32px; width: 124px; height: 140px; transform: rotate(3deg); }
.signe { position: absolute; font-family: var(--titre); font-size: 44px; line-height: 1; color: var(--vinyle); -webkit-text-stroke: 7px var(--encre); paint-order: stroke fill; }
.carte.res { left: 360px; top: 18px; width: 170px; height: 188px; background: var(--lumiere); box-shadow: 0 0 0 5px var(--vinyle), 0 0 0 8px var(--encre), 0 9px 0 5px var(--encre); }
.carte.res .lv { background: var(--p1); font-size: 18px; }
.carte.res .stat { font-size: 13px; margin-top: 3px; }
.fuser { position: absolute; left: 576px; top: 44px; width: 192px; height: 96px; background: var(--alerte); border: 4px solid var(--encre); border-radius: 20px;
  box-shadow: 0 9px 0 var(--encre); display: grid; place-items: center; align-content: center; gap: 2px; }
.fuser .mot { font-family: var(--titre); font-size: 34px; line-height: 0.95; color: var(--alerte); -webkit-text-stroke: 7px var(--encre); paint-order: stroke fill; }
.fuser .prix { display: flex; align-items: center; gap: 5px; font-family: var(--titre); font-size: 26px; line-height: 1; }
.fuser .prix svg { width: 24px; height: 24px; }
.solde { position: absolute; left: 576px; top: 160px; width: 192px; text-align: center; font-size: 14px; display: flex; justify-content: center; align-items: center; gap: 4px; }
.solde svg { width: 18px; height: 18px; }
${p.css || ''}
</style></head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <symbol id="m" viewBox="0 0 40 40">${p.svg}</symbol>
</defs></svg>

<div class="tete"><div class="nom titre contour"><span class="num titre">${i}</span><svg><use href="#m"/></svg>${p.nom}</div>
<div class="pourquoi"><b>${p.idee}</b><br>${p.pourquoi}</div>
<div class="proba"><span class="v">${p.proba} %</span><span class="l">de chances qu'une autre IA la propose${rare ? '' : '<br>(piste témoin)'}</span></div></div>

<span class="abs etiq" style="left:40px">Accueil · la route</span>
<div class="abs ecran accueil"><img src="img/accueil-${i}.png" alt=""></div>

<span class="abs etiq" style="left:672px">Fin de combat · gain figé</span>
<div class="abs ecran fin">
  <div class="fond"></div><div class="sol"></div>
  <img class="heros" src="${IMG}p-knight-cheer.png" alt="">
  <img class="ko" src="${IMG}p-skmage-corps.png" alt="">
  ${p.finAvant || ''}
  ${eclats(p)}
  <svg class="arc" viewBox="0 0 600 338"><path d="M262 188 C210 120 190 70 150 62"/></svg>
  <svg class="vol"><use href="#m"/></svg>
  <div class="bourse-mini"><svg><use href="#m"/></svg><b>1,326</b></div>
  <div class="victoire titre contour">K.O.!</div>
  <div class="gain"><svg><use href="#m"/></svg><b>+86</b></div>
  ${p.finApres || ''}
  <span class="combat">Fight 3 · Cloud Gang</span>
  <span class="suite">NEXT</span>
</div>

<div class="abs tailles">
  <div class="rang">
    <figure><svg style="width:96px;height:96px"><use href="#m"/></svg><figcaption>gain · 96 px</figcaption></figure>
    <figure><svg style="width:48px;height:48px"><use href="#m"/></svg><figcaption>compteur · 48</figcaption></figure>
    <figure><svg style="width:24px;height:24px"><use href="#m"/></svg><figcaption>prix · 24</figcaption></figure>
    <figure style="background:var(--encre);border-radius:8px;padding:8px 8px 6px"><svg style="width:24px;height:24px"><use href="#m"/></svg><figcaption style="color:var(--vinyle)">sur encre</figcaption></figure>
  </div>
  <div class="bas"><div class="bourse"><svg><use href="#m"/></svg><b>1,240</b></div><span class="note">${p.note}</span></div>
</div>

<span class="abs etiq" style="left:480px;top:458px">Dépense · fusion de deux doublons</span>
<div class="abs fusion">
  <div class="carte c1"><span class="lv">Lv 1</span><img src="${IMG}s-poele.png" alt=""><span class="n">Skillet</span></div>
  <span class="signe" style="left:148px;top:78px">+</span>
  <div class="carte c2"><span class="lv">Lv 1</span><img src="${IMG}s-poele.png" alt=""><span class="n">Skillet</span></div>
  <span class="signe" style="left:312px;top:78px">=</span>
  <div class="carte res"><span class="lv">Lv 2</span><img src="${IMG}s-poele.png" alt="" style="width:88%;margin-top:14px">${p.deco || ''}<span class="n" style="font-size:20px">Skillet</span><span class="stat">Bonk +20 %</span></div>
  <div class="fuser"><span class="mot">FUSE</span><span class="prix"><svg><use href="#m"/></svg>150</span></div>
  <div class="solde">You have <svg><use href="#m"/></svg>1,240</div>
</div>
</body></html>`;
}

const nav = await chromium.launch();
const seules = process.argv.slice(2).map(Number);
for (const [k, p] of PISTES.entries()) {
  const i = k + 1;
  if (seules.length && !seules.includes(i)) continue;
  // Accueil A avec l'icône à la place de la capsule (compteur et affiches).
  const a = await nav.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await a.goto(url(ACCUEIL));
  await a.evaluate((svg) => { const s = document.getElementById('capsule'); s.setAttribute('viewBox', '0 0 40 40'); s.innerHTML = svg; }, p.svg);
  await a.evaluate(() => document.fonts.ready);
  await a.waitForTimeout(300);
  await a.screenshot({ path: path.join(DOSSIER, `img/accueil-${i}.png`) });
  await a.close();
  fs.writeFileSync(path.join(DOSSIER, `${i}.html`), planche(p, i));
  const c = await nav.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 2 });
  await c.goto(url(path.join(DOSSIER, `${i}.html`)));
  await c.evaluate(() => document.fonts.ready);
  await c.waitForTimeout(300);
  await c.screenshot({ path: path.join(DOSSIER, `captures/${i}.png`) });
  await c.close();
  console.log('capturé', i, p.nom);
}

// Comparaison : icônes aux trois tailles et compteur, une ligne par piste.
const lignes = PISTES.map((p, k) => `
  <div class="l"><span class="n">${k + 1}</span>
  <svg viewBox="0 0 40 40" style="width:96px;height:96px">${p.svg}</svg>
  <svg viewBox="0 0 40 40" style="width:48px;height:48px">${p.svg}</svg>
  <svg viewBox="0 0 40 40" style="width:24px;height:24px">${p.svg}</svg>
  <div class="bourse"><svg viewBox="0 0 40 40">${p.svg}</svg><b>1,240</b></div>
  <div class="t"><b>${p.nom}</b><span>${p.idee}</span></div>
  <span class="p ${p.proba < 20 ? 'rare' : ''}">${p.proba} %</span></div>`).join('');
const comp = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:L;src:url(${url(path.join(process.cwd(), 'reports/maquettes-accueil/img/lilita-one-latin.woff2'))})}
@font-face{font-family:N;src:url(${url(path.join(process.cwd(), 'reports/maquettes-accueil/img/nunito-latin.woff2'))});font-weight:200 1000}
*{box-sizing:border-box}body{margin:0;width:1280px;padding:20px 28px;font-family:N;font-weight:800;color:#2B1D14;background:#C49A6C;
background-image:radial-gradient(circle,rgba(43,29,20,0.14) 1.6px,transparent 2px);background-size:16px 16px}
.l{display:flex;align-items:center;gap:26px;height:110px;border-bottom:3px dashed rgba(43,29,20,0.35)}
.l:last-child{border-bottom:0}
.n{font-family:L;font-size:30px;width:40px;height:40px;border-radius:50%;background:#2B1D14;color:#F7C325;display:grid;place-items:center}
.bourse{height:62px;display:flex;align-items:center;gap:10px;padding:0 22px 0 8px;background:#2B1D14;border-radius:31px;color:#F0E9DC}
.bourse svg{width:48px;height:48px}.bourse b{font-family:L;font-weight:400;font-size:34px}
.t{display:grid;gap:2px;width:430px}.t b{font-family:L;font-weight:400;font-size:30px;line-height:1}.t span{font-size:15px;line-height:1.2}
.p{font-family:L;font-size:30px;padding:2px 10px;border:3px solid rgba(43,29,20,0.5);border-radius:8px;transform:rotate(-3deg)}
.p.rare{border-color:#E0452B;color:#A32A17}
</style>${lignes}`;
fs.writeFileSync(path.join(DOSSIER, 'outils/_planche.html'), comp);
const pc = await nav.newPage({ viewport: { width: 1280, height: 40 + PISTES.length * 113 }, deviceScaleFactor: 2 });
await pc.goto(url(path.join(DOSSIER, 'outils/_planche.html')));
await pc.evaluate(() => document.fonts.ready);
await pc.waitForTimeout(300);
await pc.screenshot({ path: path.join(DOSSIER, 'planche.png'), fullPage: true });
fs.unlinkSync(path.join(DOSSIER, 'outils/_planche.html'));
await nav.close();
console.log('planche ok');
