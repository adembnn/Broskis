// Planche 6 · la boucle de progression sur les 10 combats, et l'écran de fin de combat.
import { page, icone, pill, etoile, CARTONS, ARME } from './economie-commun.mjs';

const C = [
  { n: 1, contre: '1 bot, puis la bande', c: 'shoebox', d: '10 s', arme: ['banana', 'Boomernana'], gain: '30-60', cumul: 70, fus: '1ʳᵉ fusion possible' },
  { n: 2, contre: 'Bande', c: 'shoebox', d: '15 min', arme: ['stapler', 'Crimson Clincher'], gain: '30-60', cumul: 140, fus: '1' },
  { n: 3, contre: 'Bande', c: 'carton', d: '1 h', arme: ['office-chair', 'Spin Blocker'], gain: '30-60', cumul: 230, fus: '2' },
  { n: 4, contre: 'Bande', c: 'shoebox', d: '15 min', arme: [null, '1ʳᵉ arme du gymnase'], gain: '30-60', cumul: 300, fus: '2-3' },
  { n: 5, contre: 'Gary the Muskrat', boss: true, c: 'boss', d: '3 h', arme: [null, 'T-Shirt Cannon', 'LEGENDARY'], gain: '80-140', cumul: 520, fus: '3-4 · 1 niv. 3', plus: 'GARY TEE' },
  { n: 6, contre: 'Bande facile', c: 'shoebox', d: '15 min', arme: ['baguette', 'Crust Buster'], gain: '30-60', cumul: 590, fus: '4' },
  { n: 7, contre: 'Bande', c: 'carton', d: '1 h', arme: ['garden-gnome', 'Gnome Wrecker'], gain: '30-60', cumul: 680, fus: '5' },
  { n: 8, contre: 'Bande', c: 'shoebox', d: '15 min', arme: [null, '1ʳᵉ arme de la piscine'], gain: '30-60', cumul: 750, fus: '5-6' },
  { n: 9, contre: 'Bande', c: 'carton', d: '1 h', arme: ['smartphone', 'Doom Scroller'], gain: '30-60', cumul: 840, fus: '6' },
  { n: 10, contre: 'Rink Rat Rhonda', boss: true, c: 'boss', d: '3 h', arme: [null, 'Roller Skate', 'LEGENDARY'], gain: '80-140', cumul: 1060, fus: '6-8 · 2-3 niv. 3', plus: 'RINK RAT TEE' },
];

const LIGNES = ['Combat', 'Contre', 'Scotch gagné (1 à 3 étoiles)', 'Carton', 'Arme débloquée', 'En plus', 'Scotch cumulé*', 'Fusions faites*'];

const cellule = (k, x) => {
  const st = `display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:6px 4px;border-left:2px dashed rgba(43,29,20,.3);${x.boss ? 'background:rgba(224,69,43,.13);' : ''}`;
  switch (k) {
    case 0: return `<div style="${st}"><div style="width:44px;height:44px;border-radius:50%;background:${x.boss ? 'var(--p1)' : 'var(--vinyle)'};color:${x.boss ? '#fff' : 'var(--encre)'};border:3px solid var(--encre);font-family:var(--titre);font-size:22px;display:grid;place-items:center">${x.boss ? '★' : x.n}</div></div>`;
    case 1: return `<div style="${st};font-family:var(--titre);font-size:${x.boss ? 17 : 16}px;line-height:1.1">${x.contre}</div>`;
    case 2: return `<div style="${st}"><span style="display:inline-flex;align-items:center;gap:4px;font-family:var(--titre);font-size:18px">${icone('tape', 22)}${x.gain}</span></div>`;
    case 3: return `<div style="${st}">${CARTONS[x.c](x.c === 'shoebox' ? 62 : 70)}<div style="font-family:var(--titre);font-size:15px">${x.d}</div></div>`;
    case 4: return `<div style="${st}">${x.arme[0] ? `<img src="${ARME(x.arme[0])}" style="height:50px">` : `<div style="width:50px;height:50px;border:3px dashed rgba(43,29,20,.6);border-radius:10px;display:grid;place-items:center;font-family:var(--titre);font-size:24px;background:${x.arme[2] ? '#F5A623' : 'transparent'}">?</div>`}
      <div style="font-size:12.5px;font-weight:900;line-height:1.15;margin-top:3px">${x.arme[1]}</div>${x.arme[2] ? `<div style="font-size:11px;font-weight:900;color:#B5650B">${x.arme[2]}</div>` : ''}</div>`;
    case 5: return `<div style="${st};font-family:var(--titre);font-size:15px">${x.plus || '<span style="opacity:.35">·</span>'}</div>`;
    case 6: return `<div style="${st};font-family:var(--titre);font-size:18px">${x.cumul}</div>`;
    case 7: return `<div style="${st};font-size:13.5px;font-weight:900">${x.fus}</div>`;
  }
};

const tableau = `<div style="display:grid;grid-template-columns:150px repeat(10,1fr);border:4px solid var(--encre);border-radius:16px;background:var(--papier);overflow:hidden;box-shadow:0 6px 0 rgba(43,29,20,.5)">
  <div style="background:var(--encre)"></div>
  <div style="grid-column:span 5;background:var(--encre);color:var(--lumiere);font-family:var(--titre);font-size:20px;padding:6px 12px">Chapitre 1 · Millbrook High School Gym</div>
  <div style="grid-column:span 5;background:#1F5F6E;color:var(--lumiere);font-family:var(--titre);font-size:20px;padding:6px 12px;border-left:3px solid var(--encre)">Chapitre 2 · la piscine municipale vidée</div>
  ${LIGNES.map((l, k) => `<div style="padding:8px 10px;font-family:var(--titre);font-size:15.5px;display:flex;align-items:center;${k ? 'border-top:2px solid rgba(43,29,20,.25);' : ''}${k >= 6 ? 'background:rgba(43,29,20,.07)' : ''}">${l}</div>
    ${C.map((x) => `<div style="${k ? 'border-top:2px solid rgba(43,29,20,.25);' : ''}${k >= 6 ? 'background:rgba(43,29,20,.07);' : ''}display:grid">${cellule(k, x)}</div>`).join('')}`).join('')}
</div>`;

const ecranW = 740, ecranH = 342;
const victoire = `<div class="ecran" style="width:${ecranW}px;height:${ecranH}px">
  <div style="position:absolute;left:18px;top:14px;background:#FFF6DA;border:3px solid var(--encre);padding:4px 16px;transform:rotate(-2deg);box-shadow:0 4px 0 rgba(43,29,20,.35)"><div class="en" style="font-size:30px;line-height:1">GOODNIGHT, MILLBROOK!</div><div style="font-size:13px;font-weight:900">FIGHT 3 · YOU WERE BOOKED TO LOSE. YOU DIDN’T.</div></div>
  <div style="position:absolute;left:22px;top:100px;display:flex;flex-direction:column;gap:6px">
    ${[['Win the fight', 1], ['Never stay down', 1], ['One showstopper', 0]].map(([t, ok]) => `<div style="display:flex;align-items:center;gap:8px;${ok ? '' : 'opacity:.6'}">${etoile(40, !!ok)}<span class="en" style="font-size:21px">${t}</span></div>`).join('')}
  </div>
  <div style="position:absolute;left:330px;top:104px;text-align:center"><div style="font-size:13px;font-weight:900">TONIGHT’S PAY</div>${pill('tape', '+50', 34)}<div style="font-size:12px;font-weight:900;margin-top:3px">30 + 10 per star</div></div>
  <div style="position:absolute;left:500px;top:84px;text-align:center">${CARTONS.carton(116)}<div style="font-family:var(--titre);font-size:16px">CARTON · 1 h</div><div style="font-size:12px;font-weight:900">into the van (slot 2)</div></div>
  <div style="position:absolute;left:22px;bottom:16px;display:flex;align-items:center;gap:10px;background:var(--vinyle);border:3px solid var(--encre);border-radius:12px;padding:4px 12px 4px 6px">
    <img src="${ARME('office-chair')}" style="height:52px"><div><div style="font-size:12px;font-weight:900;color:var(--vert)">UNLOCKED</div><div class="en" style="font-size:19px">Spin Blocker</div></div></div>
  <div class="bouton sec" style="position:absolute;right:226px;bottom:18px;height:54px;padding:0 16px;font-size:20px">REPLAY</div>
  <div class="bouton" style="position:absolute;right:20px;bottom:18px;width:194px;height:62px;font-size:27px">NEXT FIGHT</div>
</div>`;

const defaite = `<div class="ecran" style="width:${ecranW}px;height:${ecranH}px;background-color:#B79066">
  <div style="position:absolute;left:18px;top:14px;background:#FFF6DA;border:3px solid var(--encre);padding:4px 16px;transform:rotate(-2deg);box-shadow:0 4px 0 rgba(43,29,20,.35)"><div class="en" style="font-size:30px;line-height:1">BOOKED TO LOSE. AND YOU DID.</div><div style="font-size:13px;font-weight:900">FIGHT 3 · MILLBROOK GYM</div></div>
  <div style="position:absolute;left:22px;top:104px;display:flex;gap:6px">${etoile(46, false)}${etoile(46, false)}${etoile(46, false)}</div>
  <div style="position:absolute;left:22px;top:170px;width:330px" class="nigel"><b>NIGEL</b>“Booked to lose, PAID to lose. That’s the JOB, kid. Again?”</div>
  <div style="position:absolute;left:400px;top:104px;text-align:center"><div style="font-size:13px;font-weight:900">JOBBER FEE</div>${pill('tape', '+15', 34)}</div>
  <div style="position:absolute;left:560px;top:96px;text-align:center">${CARTONS.carton(86)}<div style="font-family:var(--titre);font-size:15px;background:var(--encre);color:var(--vinyle);border-radius:999px;padding:1px 10px;margin-top:3px">0:42 › 0:27</div><div style="font-size:12px;font-weight:900">the janitor hurries</div></div>
  <div class="bouton sec" style="position:absolute;right:226px;bottom:18px;height:54px;padding:0 20px;font-size:20px">HOME</div>
  <div class="bouton" style="position:absolute;right:20px;bottom:18px;width:194px;height:62px;font-size:27px">REMATCH</div>
</div>`;

const JAMAIS = ['Aucune 2ᵉ monnaie « premium »', 'Aucun moyen de payer ou de regarder une pub pour ouvrir plus vite', 'Ni énergie ni vies : on rejoue autant qu’on veut', 'Aucune série qui se remet à zéro si on rate un jour', 'Aucune offre à durée limitée', 'Aucun carton mystère : le contenu est écrit dessus, les chances lisibles', 'Rien qui ne se gagne pas en jouant', 'Aucune fusion obligatoire pour gagner : le combat est réglé au niveau 1'];

export default page('BROSKIS · #17 · Boucle', `
<h1>6 · La boucle sur les 10 combats : ce qu’on gagne après chaque soir</h1>
<p class="sous">Les choix retenus le 2026-10-28 (monnaie TAPE, 4 niveaux de scotch, cartons posés sur la route, étoiles « show propre », 4 tenues : 2 paliers d’étoiles et 2 t-shirts de boss). On démarre avec 2 armes (Pan of Steel, Quack Attack) ; on part au combat avec 2 armes de sa collection, la 3ᵉ ligne du HUD reste pour le ramassage. Chaque victoire de bande débloque l’arme grisée de l’accueil ; les 8 autres armes de salle sortent des cases « ??? » des cartons (environ 6 pendant le test).</p>
<div class="principe">Maquette de principe : rien de visuel n’est retenu</div>
${tableau}
<p style="font-size:13.5px;margin:8px 0 0">* Estimations pour un joueur moyen (2 étoiles par combat, cartons ouverts au fil de l’eau). Aucune simulation n’a été lancée : à mesurer avec la fiche #18 (difficulté). 27 copies au total ; une fusion au niveau 2 coûte 1 doublon + 50.</p>
<div style="display:grid;grid-template-columns:${ecranW + 20}px ${ecranW + 20}px;gap:30px;margin-top:28px">
  <div><div class="t" style="font-size:24px;margin-bottom:8px">Fin de combat, victoire (texte du jeu en anglais)</div>${victoire}</div>
  <div><div class="t" style="font-size:24px;margin-bottom:8px">Fin de combat, défaite : le jobber est payé quand même</div>${defaite}</div>
</div>
<div class="carte" style="margin-top:28px"><div class="t" style="font-size:26px;margin-bottom:8px">Ce qui n’existe pas dans BROSKIS (rien ne pousse à dépenser de l’argent réel)</div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:12px">${JAMAIS.map((j) => `<div style="border:3px solid var(--encre);border-radius:12px;padding:8px 12px;background:var(--vinyle);font-size:15.5px;font-weight:800;display:flex;gap:8px;align-items:flex-start"><span class="en" style="color:var(--p1);font-size:20px;line-height:1">✘</span>${j}</div>`).join('')}</div>
</div>
<p class="refs"><b>Chez les autres :</b> Brawl Stars a remplacé ses boîtes aléatoires par une route de récompenses visibles (2022) ; Archero et Survivor.io donnent un gain permanent après chaque partie, même perdue ; R9 : une bande facile juste après chaque boss (combat 6) ; R10 : la récompense de demain annoncée plutôt qu’une série punitive.</p>
`);
