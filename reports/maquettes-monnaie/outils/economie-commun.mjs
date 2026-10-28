// Fiche #17 · briques communes des planches d'économie : CSS, icônes de monnaie, cartons, étoiles, ruban.
import { PISTES } from './pistes.mjs';

export const E = '#2B1D14';
const SW = 'stroke="#2B1D14" stroke-linejoin="round"';

export const CSS = `
@font-face { font-family: "Lilita One"; src: url(../../maquettes-accueil/img/lilita-one-latin.woff2) format("woff2"); font-display: block; }
@font-face { font-family: "Nunito"; src: url(../../maquettes-accueil/img/nunito-latin.woff2) format("woff2"); font-weight: 200 1000; font-display: block; }
:root { --encre:#2B1D14; --vinyle:#F0E9DC; --papier:#F3E3C3; --carton:#C49A6C; --alerte:#F7C325; --lumiere:#FFF6DA;
  --p1:#E0452B; --p1f:#A32A17; --vert:#3E9B5A; --aqua:#2FA7A0; --gris:#8A918F;
  --titre:"Lilita One", sans-serif; --texte:"Nunito", sans-serif; }
* { box-sizing: border-box; }
html, body { margin: 0; }
body { width: 1600px; padding: 34px 44px 30px; font-family: var(--texte); font-weight: 700; color: var(--encre); font-size: 17px; line-height: 1.32;
  -webkit-font-smoothing: antialiased; background-color: var(--carton);
  background-image: radial-gradient(circle, rgba(43,29,20,0.13) 1.6px, transparent 2px); background-size: 16px 16px; }
.t { font-family: var(--titre); font-weight: 400; letter-spacing: 0.2px; }
h1 { font-family: var(--titre); font-weight: 400; font-size: 50px; line-height: 1; margin: 0 0 8px; }
.sous { font-size: 19px; max-width: 1380px; margin: 0 0 12px; }
.principe { display: inline-block; background: var(--alerte); border: 3px solid var(--encre); border-radius: 9px; padding: 3px 12px;
  font-family: var(--titre); font-size: 17px; transform: rotate(-1deg); box-shadow: 0 3px 0 rgba(43,29,20,.5); margin-bottom: 18px; }
.carte { background: var(--papier); border: 4px solid var(--encre); border-radius: 16px; box-shadow: 0 6px 0 rgba(43,29,20,.5);
  padding: 16px 18px; position: relative; }
.carte.reco { box-shadow: 0 0 0 5px var(--p1), 0 9px 0 rgba(43,29,20,.5); }
.reco-tag { position: absolute; top: -17px; right: 16px; background: var(--p1); color: #fff; font-family: var(--titre); font-size: 18px;
  padding: 2px 12px; border: 3px solid var(--encre); border-radius: 9px; transform: rotate(3deg); z-index: 3; }
.lettre { font-family: var(--titre); font-size: 30px; color: var(--p1); margin-right: 6px; }
.nom { font-family: var(--titre); font-size: 28px; line-height: 1.05; }
.lbl { font-family: var(--titre); font-size: 15px; letter-spacing: .4px; color: var(--p1f); margin-top: 8px; display: block; }
.p { margin: 2px 0 0; font-size: 16px; }
.nigel { align-self: end; margin-top: 10px; background: var(--encre); color: var(--lumiere); border-radius: 12px; padding: 8px 12px; font-size: 15.5px; font-weight: 800; position: relative; }
.nigel b { color: var(--alerte); font-family: var(--titre); font-weight: 400; margin-right: 6px; }
.pill { display: inline-flex; align-items: center; gap: 8px; background: var(--encre); color: var(--vinyle); border-radius: 999px; padding: 5px 16px 5px 7px;
  font-family: var(--titre); font-size: 26px; line-height: 1; box-shadow: 0 3px 0 rgba(0,0,0,.25); }
.refs { margin-top: 18px; font-size: 13.5px; color: rgba(43,29,20,.85); font-weight: 700; }
.refs b { font-family: var(--titre); font-weight: 400; color: var(--encre); }
.en { font-family: var(--titre); font-weight: 400; }
.grille { display: grid; gap: 24px; }
.ecran { position: relative; width: 832px; height: 384px; border: 10px solid #1A120C; border-radius: 30px; overflow: hidden; box-shadow: 0 8px 0 rgba(43,29,20,.55);
  background-color: #D7B07E; background-image: radial-gradient(circle, rgba(43,29,20,0.12) 1.4px, transparent 1.8px); background-size: 14px 14px; }
.bouton { display: inline-flex; align-items: center; justify-content: center; font-family: var(--titre); color: var(--encre); background: var(--alerte);
  border: 4px solid var(--encre); border-radius: 16px; box-shadow: 0 5px 0 var(--encre); }
.bouton.sec { background: var(--vinyle); }
.tape { position: absolute; height: 15%; border-top: 3px solid var(--encre); border-bottom: 3px solid var(--encre);
  background: linear-gradient(#D5DDD9 0 30%, #AEB6B3 30% 100%);
  clip-path: polygon(0 0, 100% 0, 96% 25%, 100% 50%, 95% 75%, 100% 100%, 0 100%, 4% 75%, 0 50%, 5% 25%); }
.tape.or { background: linear-gradient(#FFE38A 0 30%, #E9AE1E 30% 100%); }
.tape.rouge { background: linear-gradient(#F58C77 0 30%, #E0452B 30% 100%); }
`;

const tapePiste = PISTES.find((p) => p.nom === 'TAPE');

function starburst() {
  const pts = [];
  for (let i = 0; i < 28; i++) {
    const r = i % 2 ? 14 : 22.5, a = (i * Math.PI) / 14 - Math.PI / 2;
    pts.push(`${(24 + r * Math.cos(a)).toFixed(1)},${(24 + r * Math.sin(a)).toFixed(1)}`);
  }
  return pts.join(' ');
}

export const ICONES = {
  tape: { vb: '0 0 40 40', svg: tapePiste.svg },
  comps: { vb: '0 0 48 48', svg: `
    <g transform="translate(3 -4) rotate(12 24 24)"><path d="M6 13H42V20A4 4 0 0 0 42 28V35H6V28A4 4 0 0 0 6 20Z" fill="#3FB5A8" ${SW} stroke-width="2.6"/></g>
    <g transform="translate(-1 3) rotate(-12 24 24)"><path d="M6 13H42V20A4 4 0 0 0 42 28V35H6V28A4 4 0 0 0 6 20Z" fill="#F7C325" ${SW} stroke-width="2.6"/>
    <path d="M15 15.5V32.5" stroke="#2B1D14" stroke-width="1.8" stroke-dasharray="2.2 2.4"/>
    <text x="27.4" y="27.4" text-anchor="middle" font-family="Lilita One" font-size="9" fill="#E0452B">COMP</text>
    <path d="M8.6 16.6h3.6" stroke="#FFF6DA" stroke-width="1.8" stroke-linecap="round"/></g>` },
  bolts: { vb: '0 0 48 48', svg: `<g transform="rotate(-28 24 25)">
    <rect x="19" y="13" width="10" height="31" rx="2" fill="#D5DDD9" ${SW} stroke-width="2.6"/>
    <path d="M19.5 19l9 2.4M19.5 24l9 2.4M19.5 38l9 2.4" stroke="#8A918F" stroke-width="1.8"/>
    <path d="M10 4H38V14H10Z" fill="#B7C0BD" ${SW} stroke-width="2.6"/>
    <path d="M19 4V14M29 4V14" stroke="#2B1D14" stroke-width="1.6"/>
    <path d="M12 6.8H17" stroke="#FFF6DA" stroke-width="2" stroke-linecap="round"/>
    <path d="M30.5 5.4H36.6V10.2Q33.4 12.4 30.5 8.8Z" fill="#E0452B"/>
    <path d="M12 27H36V35H12Z" fill="#8A918F" ${SW} stroke-width="2.6"/>
    <path d="M20 27V35M28 27V35" stroke="#2B1D14" stroke-width="1.5"/>
    <path d="M13.6 29.2H18.4" stroke="#D5DDD9" stroke-width="1.8" stroke-linecap="round"/></g>` },
  pops: { vb: '0 0 48 48', svg: `<polygon points="${starburst()}" fill="#F7C325" ${SW} stroke-width="2.6"/>
    <text x="24" y="29" text-anchor="middle" font-family="Lilita One" font-size="13" fill="#E0452B" stroke="#2B1D14" stroke-width="0.9" paint-order="stroke" transform="rotate(-9 24 24)">POP!</text>` },
  gas: { vb: '0 0 48 48', svg: `<g transform="rotate(-8 24 24)">
    <g transform="rotate(-14 22 15)"><rect x="10" y="6" width="26" height="15" rx="1.5" fill="#7FBF6A" ${SW} stroke-width="2.4"/>
    <circle cx="23" cy="13.5" r="4" fill="none" stroke="#2F6B2A" stroke-width="1.6"/></g>
    <path d="M5 18H43V41H5Z" fill="#E8C88A" ${SW} stroke-width="2.6"/>
    <path d="M5 18L24 31L43 18" fill="#D9AE66" ${SW} stroke-width="2.4"/>
    <text x="24" y="39.4" text-anchor="middle" font-family="Lilita One" font-size="9" fill="#E0452B">GAS</text></g>` },
  quarters: { vb: '0 0 48 48', svg: `<circle cx="24" cy="24" r="19.5" fill="#C9D1CE" ${SW} stroke-width="2.6"/>
    <circle cx="24" cy="24" r="15" fill="none" stroke="#8A918F" stroke-width="2" stroke-dasharray="1.6 1.8"/>
    <text x="24" y="29.4" text-anchor="middle" font-family="Lilita One" font-size="15" fill="#5F6664">25¢</text>
    <path d="M10.6 17.4a14.6 14.6 0 0 1 7 -7.2" stroke="#FFF6DA" stroke-width="2.8" fill="none" stroke-linecap="round"/>` },
};

export const icone = (k, t) => `<svg viewBox="${ICONES[k].vb}" width="${t}" height="${t}" style="display:block;overflow:visible">${ICONES[k].svg}</svg>`;
export const pill = (k, n, t = 34) => `<span class="pill">${icone(k, t)}<span>${n}</span></span>`;

// Étoile à 5 branches, pleine ou vide.
export function etoile(t, pleine = true) {
  const pts = [];
  for (let i = 0; i < 10; i++) {
    const r = i % 2 ? 9.2 : 21, a = (i * Math.PI) / 5 - Math.PI / 2;
    pts.push(`${(24 + r * Math.cos(a)).toFixed(1)},${(25 + r * Math.sin(a)).toFixed(1)}`);
  }
  return `<svg viewBox="0 0 48 48" width="${t}" height="${t}" style="display:inline-block;vertical-align:middle"><polygon points="${pts.join(' ')}"
    fill="${pleine ? '#F7C325' : '#B8956A'}" stroke="#2B1D14" stroke-width="3.4" stroke-linejoin="round"/>${pleine ? '<path d="M17 19l4-1" stroke="#FFF6DA" stroke-width="2.6" stroke-linecap="round"/>' : ''}</svg>`;
}

// Carton « LOST & FOUND » vu de trois quarts. W largeur, H hauteur, D profondeur.
export function carton({ W = 70, H = 52, D = 28, face = '#D9A866', cote = '#B9864A', dessus = '#E8C07F', ruban = '#AEB6B3', rubanC = '#D5DDD9',
  etiquette = 'LOST & FOUND', couvercle = null, etoileOr = false, largeur = 160 }) {
  const x0 = 8, y0 = 8 + D * 0.5, vbW = x0 * 2 + W + D, vbH = y0 + H + 8, tw = Math.max(9, W * 0.15), tx = x0 + W / 2 - tw / 2;
  const s = `stroke="#2B1D14" stroke-width="3" stroke-linejoin="round"`;
  let g = '';
  g += `<path d="M${x0} ${y0}H${x0 + W}V${y0 + H}H${x0}Z" fill="${face}" ${s}/>`;
  g += `<path d="M${x0 + W} ${y0}L${x0 + W + D} ${y0 - D / 2}V${y0 - D / 2 + H}L${x0 + W} ${y0 + H}Z" fill="${cote}" ${s}/>`;
  g += `<path d="M${x0} ${y0}L${x0 + D} ${y0 - D / 2}H${x0 + W + D}L${x0 + W} ${y0}Z" fill="${dessus}" ${s}/>`;
  if (couvercle) {
    const c = H * 0.28;
    g += `<path d="M${x0} ${y0}H${x0 + W}V${y0 + c}H${x0}Z" fill="${couvercle}" ${s}/>`;
    g += `<path d="M${x0 + W} ${y0}L${x0 + W + D} ${y0 - D / 2}V${y0 - D / 2 + c}L${x0 + W} ${y0 + c}Z" fill="${couvercle}" ${s} style="filter:brightness(.82)"/>`;
  } else {
    g += `<path d="M${x0 + W / 2} ${y0}L${x0 + W / 2 + D} ${y0 - D / 2}" stroke="#2B1D14" stroke-width="1.6" opacity=".55"/>`;
  }
  g += `<path d="M${tx} ${y0}L${tx + D} ${y0 - D / 2}H${tx + tw + D}L${tx + tw} ${y0}Z" fill="${ruban}" stroke="#2B1D14" stroke-width="2"/>`;
  g += `<path d="M${tx} ${y0}H${tx + tw}V${y0 + H * 0.36}L${tx + tw * 0.7} ${y0 + H * 0.32}L${tx + tw * 0.4} ${y0 + H * 0.38}L${tx} ${y0 + H * 0.33}Z" fill="${ruban}" stroke="#2B1D14" stroke-width="2"/>`;
  g += `<path d="M${tx + 2} ${y0 + 3}V${y0 + H * 0.28}" stroke="${rubanC}" stroke-width="2" stroke-linecap="round"/>`;
  if (etiquette) {
    const ly = y0 + H * 0.52, lh = H * 0.36;
    g += `<g transform="rotate(-4 ${x0 + W / 2} ${ly + lh / 2})"><rect x="${x0 + 6}" y="${ly}" width="${W - 12}" height="${lh}" rx="2" fill="#FFF6DA" stroke="#2B1D14" stroke-width="2"/>
      <text x="${x0 + W / 2}" y="${ly + lh * 0.66}" text-anchor="middle" font-family="Lilita One" font-size="${Math.min(lh * 0.55, (W - 16) / (etiquette.length * 0.52))}" fill="#2B1D14">${etiquette}</text></g>`;
  }
  if (etoileOr) {
    const cx = x0 + W + D * 0.5, cy = y0 + H * 0.3;
    const pts = [];
    for (let i = 0; i < 10; i++) { const r = i % 2 ? 4.6 : 10, a = (i * Math.PI) / 5 - Math.PI / 2; pts.push(`${(cx + r * Math.cos(a)).toFixed(1)},${(cy + r * Math.sin(a)).toFixed(1)}`); }
    g += `<polygon points="${pts.join(' ')}" fill="#F7C325" stroke="#2B1D14" stroke-width="2.2" stroke-linejoin="round"/>`;
  }
  return `<svg viewBox="0 0 ${vbW} ${vbH}" width="${largeur}" style="display:block;overflow:visible">${g}</svg>`;
}

export const CARTONS = {
  shoebox: (l) => carton({ W: 74, H: 34, D: 30, face: '#F0E9DC', cote: '#D6CBB8', dessus: '#F7F1E6', couvercle: '#E0452B', etiquette: 'LOST', largeur: l }),
  carton: (l) => carton({ W: 70, H: 54, D: 30, largeur: l }),
  gros: (l) => carton({ W: 84, H: 66, D: 34, face: '#C98F4E', cote: '#A8733A', dessus: '#DDA866', ruban: '#E0452B', rubanC: '#F58C77', largeur: l }),
  boss: (l) => carton({ W: 84, H: 66, D: 34, face: '#C98F4E', cote: '#A8733A', dessus: '#DDA866', ruban: '#E9AE1E', rubanC: '#FFE38A', etoileOr: true, largeur: l }),
};

export const ARME = (f) => `../../../public/assets/armes/${f}.png`;

export function page(titre, corps) {
  return `<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>${titre}</title><style>${CSS}</style></head><body>${corps}</body></html>`;
}
