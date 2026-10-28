// Planche 2 · fusion des doublons et niveaux d'amélioration.
import { page, icone, pill, ARME } from './economie-commun.mjs';

// Bandes de scotch posées sur la poêle (en % de l'image 512×326).
const BANDES = [
  { l: 22, t: 60, w: 30, r: -38 },
  { l: 74, t: 14, w: 17, r: 48 },
  { l: 60, t: 66, w: 28, r: 32 },
];
export function poele(niv, larg = 220) {
  const n = niv === 1 ? 0 : niv === 2 ? 1 : 3;
  const cls = niv === 4 ? 'tape or' : 'tape';
  const bandes = BANDES.slice(0, n).map((b) => `<div class="${cls}" style="left:${b.l}%;top:${b.t}%;width:${b.w}%;transform:rotate(${b.r}deg)"></div>`).join('');
  const eclat = niv === 4 ? `<svg viewBox="0 0 40 40" style="position:absolute;right:-4%;top:-14%;width:24%"><path d="M20 2L24 16L38 20L24 24L20 38L16 24L2 20L16 16Z" fill="#FFE38A" stroke="#2B1D14" stroke-width="2.4" stroke-linejoin="round"/></svg>` : '';
  return `<div style="position:relative;width:${larg}px;aspect-ratio:512/326"><img src="${ARME('frying-pan')}" style="width:100%;display:block">${bandes}${eclat}</div>`;
}

const NIVEAUX = [
  { n: 1, nom: 'PLAIN', cout: 'Gagnée sur la route ou dans un carton', effet: 'L’arme telle que l’équilibrage la règle (#18 se cale sur ce niveau).' },
  { n: 2, nom: 'TAPED', cout: '1 doublon + 50', effet: '+10 % de dégâts. Une bande de scotch gris.' },
  { n: 3, nom: 'DOUBLE TAPED', cout: '2 doublons + 150', effet: '+10 % de dégâts encore, recharge −10 %. Trois bandes.' },
  { n: 4, nom: 'GOLD TAPE', cout: '4 doublons + 400', effet: 'Son trait renforcé (poêle : bouclier plus large). Scotch doré. Hors de portée en 10 combats, sauf chance.' },
];

const niveau = (v) => `<div style="display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center">
  <div style="height:150px;display:grid;place-items:center">${poele(v.n, 210)}</div>
  <div class="en" style="font-size:24px">${v.n} · ${v.nom}</div>
  <div style="display:inline-flex;align-items:center;gap:6px;background:var(--encre);color:var(--vinyle);border-radius:999px;padding:3px 12px 3px 6px;font-size:15px">${v.n === 1 ? '' : icone('tape', 22)}${v.cout}</div>
  <div style="font-size:15px;max-width:250px">${v.effet}</div></div>`;

const fleche = `<div style="align-self:center;font-family:var(--titre);font-size:44px;color:var(--p1);margin-top:-80px">›</div>`;

const OPTIONS = [
  { l: 'A', nom: 'Les 4 tours de scotch', reco: true,
    vis: `<div style="display:flex;gap:4px;align-items:center">${[1, 2, 3, 4].map((n) => poele(n, 70)).join('')}</div>`,
    pour: 'Le geste (scotcher deux copies) et le prix (du scotch) racontent la même chose. 4 niveaux : la plupart des armes atteignent 2, quelques-unes 3 pendant le test.',
    contre: 'Il faut dessiner le scotch sur chaque arme (3 bandes par arme, 20 armes).' },
  { l: 'B', nom: 'Le look seul, zéro stat',
    vis: `<div style="display:flex;gap:4px;align-items:center">${poele(1, 70)}<span class="en" style="font-size:22px">=</span>${poele(4, 70)}<span style="font-size:13px;margin-left:6px">mêmes dégâts</span></div>`,
    pour: 'Aucun risque d’équilibrage : un joueur sans fusion joue exactement le même jeu.',
    contre: 'Peu de raison de fusionner ; la monnaie perd son seul usage.' },
  { l: 'C', nom: 'Niveaux 1 à 9 (Clash Royale)',
    vis: `<div style="display:flex;gap:10px;align-items:center"><div style="width:62px;height:62px;border:3px solid var(--encre);border-radius:12px;background:#BDB6AA;display:grid;place-items:center"><img src="${ARME('frying-pan')}" style="width:52px"></div>
      <div><div class="en" style="font-size:20px">LV 3 <span style="opacity:.5">/ 9</span></div><div style="width:120px;height:14px;border:3px solid var(--encre);border-radius:8px;background:#fff;overflow:hidden"><div style="width:75%;height:100%;background:var(--vert)"></div></div><div style="font-size:12.5px">3/4 copies</div></div></div>`,
    pour: 'Système connu de tous, très long à épuiser.',
    contre: 'En 10 combats, on n’atteint que le niveau 3 : 6 niveaux affichés et inaccessibles. Mur de puissance plus tard (R10).' },
  { l: 'D', nom: 'Monter de rareté (Archero)',
    vis: `<div style="display:flex;gap:6px;align-items:center">${[0, 1, 2].map(() => `<div style="width:42px;height:42px;border:3px solid var(--encre);border-radius:9px;background:#BDB6AA;display:grid;place-items:center"><img src="${ARME('rubber-duck')}" style="width:30px"></div>`).join('')}
      <span class="en" style="font-size:24px;color:var(--p1)">›</span><div style="width:56px;height:56px;border:3px solid var(--encre);border-radius:11px;background:#3B8BE8;display:grid;place-items:center"><img src="${ARME('rubber-duck')}" style="width:42px"></div></div>`,
    pour: 'Très désirable : on fabrique soi-même une arme Rare.',
    contre: 'Contredit la #15 : la rareté est fixée par arme (8/6/4/2). Il faut 3 copies : rare en 10 combats.' },
  { l: 'E', nom: 'Les doublons fondent en scotch',
    vis: `<div style="display:flex;gap:8px;align-items:center"><div style="width:52px;height:52px;border:3px solid var(--encre);border-radius:10px;background:#BDB6AA;display:grid;place-items:center"><img src="${ARME('rubber-duck')}" style="width:38px"></div>
      <span class="en" style="font-size:24px;color:var(--p1)">›</span>${pill('tape', '+25', 26)}</div>`,
    pour: 'Un seul flux : tout doublon devient de la monnaie, la monnaie achète les niveaux. Rien n’est jamais « inutile ».',
    contre: 'On perd le geste de la fusion que tu as choisi (R12) : on n’assemble plus deux objets.' },
  { l: 'F', nom: 'Le mash-up (hors piste)',
    vis: `<div style="display:flex;gap:6px;align-items:center"><img src="${ARME('frying-pan')}" style="width:56px"><span class="en" style="font-size:22px">+</span><img src="${ARME('rubber-duck')}" style="width:34px"><span class="en" style="font-size:24px;color:var(--p1)">›</span>
      <div style="position:relative;width:86px"><img src="${ARME('frying-pan')}" style="width:86px;display:block"><img src="${ARME('rubber-duck')}" style="position:absolute;width:34px;left:30px;top:6px;transform:rotate(-12deg)"><div class="tape" style="left:30%;top:46%;width:40%;transform:rotate(-20deg)"></div></div></div>`,
    pour: 'Scotcher deux armes DIFFÉRENTES : une poêle à canard qui pare et explose. Le bricolage de tournée poussé au bout.',
    contre: 'Chaque paire est un objet et un réglage neufs : impossible pour la v1. Idée de v2.' },
];

const option = (o) => `<div class="carte${o.reco ? ' reco' : ''}">${o.reco ? '<div class="reco-tag">ma reco</div>' : ''}
  <div><span class="lettre">${o.l}</span><span class="nom" style="font-size:24px">${o.nom}</span></div>
  <div style="height:96px;display:flex;align-items:center;margin:4px 0">${o.vis}</div>
  <span class="lbl">POUR</span><p class="p">${o.pour}</p><span class="lbl">CONTRE</span><p class="p">${o.contre}</p></div>`;

const carteArme = (niv, extra = '') => `<div style="width:190px;background:var(--vinyle);border:4px solid var(--encre);border-radius:16px;padding:8px;text-align:center;position:relative;${extra}">
  <div style="background:#BDB6AA;border:3px solid var(--encre);border-radius:11px;height:112px;display:grid;place-items:center">${poele(niv, 150)}</div>
  <div class="en" style="font-size:19px;margin-top:5px">Pan of Steel</div>
  <div style="font-size:13px;font-weight:900">COMMON · ${niv === 1 ? 'PLAIN' : 'TAPED'}</div></div>`;

const ecranFusion = `<div class="ecran">
  <div style="position:absolute;left:16px;top:12px" class="bouton sec"><span style="font-size:26px;padding:0 14px">‹</span></div>
  <div style="position:absolute;left:96px;top:14px;background:var(--papier);border:3px solid var(--encre);padding:2px 14px;transform:rotate(-2deg)" class="en"><span style="font-size:28px">THE TAPE TABLE</span></div>
  <div style="position:absolute;right:18px;top:14px">${pill('tape', '1,240', 28)}</div>
  <div style="position:absolute;left:56px;top:80px">${carteArme(1)}
    <div style="margin-top:8px;width:190px;height:22px;border:3px solid var(--encre);border-radius:10px;background:#fff;overflow:hidden;position:relative"><div style="width:100%;height:100%;background:var(--vert)"></div><span style="position:absolute;inset:0;text-align:center;font-size:13px;font-weight:900;line-height:16px;color:#fff">COPIES 2 / 2</span></div></div>
  <div style="position:absolute;left:266px;top:142px;text-align:center" class="en"><div style="font-size:54px;line-height:1">+</div>${pill('tape', '50', 26)}</div>
  <div style="position:absolute;left:390px;top:80px">${carteArme(2, 'box-shadow:0 0 0 5px var(--alerte),0 0 26px 8px rgba(247,195,37,.7)')}</div>
  <div style="position:absolute;left:606px;top:92px;width:200px;font-size:15px;font-weight:900">
    <div class="en" style="font-size:20px;margin-bottom:4px">LEVEL 2</div>
    <div style="display:flex;justify-content:space-between;border-bottom:2px dashed rgba(43,29,20,.35);padding:3px 0">Damage <span>20 › <b style="color:var(--vert)">22</b></span></div>
    <div style="display:flex;justify-content:space-between;border-bottom:2px dashed rgba(43,29,20,.35);padding:3px 0">Reload <span>2.0 s</span></div>
    <div style="display:flex;justify-content:space-between;padding:3px 0">Next <span>2 copies + 150</span></div></div>
  <div class="bouton" style="position:absolute;left:606px;bottom:22px;width:196px;height:66px;font-size:30px">TAPE ’EM!</div>
</div>`;

export default page('BROSKIS · #17 · Fusion', `
<h1>2 · La fusion des doublons : ce qu’elle change, et combien de niveaux</h1>
<p class="sous">Deux copies d’une même arme se scotchent ensemble à la table de l’équipe (le lore A l’appelait « la table du gaffer »). L’arme garde sa rareté, gagne un niveau, et le scotch se voit dessus. Le chiffre du niveau ne sert qu’au menu ; en combat, on lit le scotch.</p>
<div class="principe">Maquette de principe : rien de visuel n’est retenu</div>
<div class="carte reco" style="padding:20px 24px 18px"><div class="reco-tag">ma reco · A en détail</div>
  <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px">
    ${NIVEAUX.map(niveau).join(fleche)}
  </div>
  <div class="nigel" style="max-width:1100px;margin:14px auto 0"><b>NIGEL</b>“Two pans, one roll of tape. That’s not cheating, kid. That’s ENGINEERING.”</div>
</div>
<div style="display:grid;grid-template-columns:852px 1fr;gap:26px;margin-top:30px;align-items:start">
  <div><div class="t" style="font-size:24px;margin-bottom:8px">L’écran de fusion (téléphone en paysage, taille réelle d’un écran de 832 × 384 ; chiffres d’exemple)</div>${ecranFusion}</div>
  <div class="carte"><div class="t" style="font-size:24px">Pourquoi 4 niveaux et pas 9</div>
    <p class="p">En 10 combats, environ <b>27 copies</b> tombent des cartons (planche 3). Réparties sur une douzaine d’armes, cela donne <b>6 à 8 fusions au niveau 2</b> et <b>2 ou 3 au niveau 3</b>. Le niveau 4 reste une promesse visible.</p>
    <p class="p" style="margin-top:8px">Bonus total plafonné à <b>+20 % de dégâts</b> : le combat reste réglé pour une arme au niveau 1 (fiche #18). Une fusion rend plus à l’aise, jamais obligatoire.</p>
    <p class="p" style="margin-top:8px">Le niveau d’une arme ramassée en combat, lâchée par un bot : toujours 1.</p></div>
</div>
<div class="t" style="font-size:30px;margin:30px 0 14px">Les 6 façons de faire, pour comparer</div>
<div class="grille" style="grid-template-columns:repeat(3,1fr)">${OPTIONS.map(option).join('')}</div>
<p class="refs"><b>Chez les autres :</b> Clash Royale, cartes + or par niveau (jusqu’à 14-15) ; Archero, 3 objets identiques montent d’une rareté, puis les capacités s’arrêtent à Epic ; Brawl Stars, des « power points » et de l’or ; Shadow Fight 2, de l’argent seul. R10 met en garde contre le mur de puissance des chapitres 5 à 7.</p>
`);
