// Écrit les huit maquettes de situation (A2/A3 × bande, boss, ramassage, super) à partir de pièces communes.
// Lancer depuis la racine : node reports/maquettes-hud/outil/generer-situations.mjs
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';

const DIR = join(import.meta.dirname, '..');

const ICO = {
  blaster: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M3 12h9M8 7l6 5-6 5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="19" cy="12" r="2"/></svg>',
  grenade: '<svg viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="14" r="7"/><path d="M12 7V4m-2.5 0h5M9 6l-1.5-2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
  shield: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2.5 19.5 5.5v6c0 5-3.2 8.4-7.5 10-4.3-1.6-7.5-5-7.5-10v-6z"/></svg>',
  canard: '<svg viewBox="0 0 24 24" fill="currentColor"><circle cx="9" cy="8" r="4.2"/><path d="M12.6 7.2 17 6.4l-3.6 3.2z"/><path d="M3 14.5c0-2 1.6-3.2 3.6-3.2h4.6c2 0 3.3-1.6 5.6-1.6 2.6 0 4.2 2 4.2 4.6 0 3.8-3.4 6.2-9 6.2S3 18.3 3 14.5z"/><circle cx="9.8" cy="7.4" r="1" fill="#F0E9DC"/></svg>',
};
const SVG = {
  saut: '<svg viewBox="0 0 24 24"><path d="M5 16l7-7 7 7" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  parade: '<svg viewBox="0 0 24 24"><path d="M9 3.5a10 10 0 0 0 0 17M14.5 7a6 6 0 0 0 0 10" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>',
  change: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M19.5 9.5A8 8 0 0 0 5 7.5M4.5 14.5A8 8 0 0 0 19 16.5"/><path d="M5 3v4.5h4.5M19 21v-4.5h-4.5"/></svg>',
  bro: '<svg viewBox="0 0 24 24" fill="currentColor" stroke="#2B1D14" stroke-width="1.6" stroke-linejoin="round"><path d="M13.5 2 4.5 13.5h6.5L9.5 22l10-12.5H13z"/></svg>',
  vise: '<svg viewBox="0 0 30 26"><path d="M3 3h24L15 23z" fill="currentColor" stroke="#2B1D14" stroke-width="2.5" stroke-linejoin="round"/><circle cx="15" cy="10" r="3" fill="#2B1D14"/></svg>',
  paf: '<svg viewBox="0 0 40 40"><path d="M20 1l4 11 11-5-5 11 9 5-11 3 3 12-9-8-7 10-1-12-12 1 8-9-8-8 12 0z" fill="#F7C325" stroke="#2B1D14" stroke-width="2.5" stroke-linejoin="round"/><path d="M20 13l2 5 5-1-3 4 3 4-5-1-2 5-2-5-5 1 3-4-3-4 5 1z" fill="#F0E9DC"/></svg>',
};
const CAT = { blaster: 'var(--cat-blaster)', grenade: 'var(--cat-grenade)', shield: 'var(--cat-shield)' };
const ARMES = {
  blaster: { nom: 'BACKUP BLASTER', ico: ICO.blaster, cat: CAT.blaster },
  popper: { nom: 'PARTY POPPER', ico: ICO.grenade, cat: CAT.grenade },
  lid: { nom: 'TRUSTY LID', ico: ICO.shield, cat: CAT.shield },
  canard: { nom: 'RUBBER DUCK', ico: ICO.canard, cat: CAT.grenade },
};

const portrait = (bot, vies, cls = '') => `<div class="qui${bot ? ' bot' : ''}${cls ? ' ' + cls : ''}"><div class="portrait${bot ? ' bot' : ''}"><img src="assets/${bot ? 'p2' : 'p1'}.png" alt=""></div><div class="vies">${vies.map((v) => `<span class="vie${v ? '' : ' perdue'}"></span>`).join('')}</div></div>`;
const tete = (chrono, bots) => `<div class="tete" data-bloc="haut">${portrait(false, [1, 1])}<div class="chrono titre">${chrono}</div><div class="bots">${bots.map((b) => portrait(true, b.vies, b.cls)).join('')}</div></div>`;
const bulleJ1 = '<div class="bulle j1 titre" data-bloc="bulle P1" data-hors-bord><span class="pct contour" style="--c:#F6BA26">58<small>%</small></span></div>';
const bulleBot = (nom, x, y, pct, { c, cls = '' } = {}) => `<div class="bulle titre ${cls}" data-bloc="${nom}" data-hors-bord style="left:${x}px;top:${y}px"><span class="pct contour"${c ? ` style="--c:${c}"` : ''}>${pct}<small>%</small></span></div>`;
const joy = '<div class="joy trans" data-bloc="joystick"><i></i></div>';

// Grappe A2 : arme en main sur le tir, SWAP montre la suivante, BRO seulement plein
function grappeA2({ main = ARMES.blaster, suivante = ARMES.popper, neuf = false } = {}) {
  return `<div class="grappe">
    <div class="btn tir trans tap" data-bloc="TIR"><span class="charge" style="--k:.62"></span>
      <span class="arme-tir" style="--cat:${main.cat}">${main.ico}</span><span class="ruban">${main.nom}</span>${neuf ? '<span class="neuf" style="left:-6px;top:-4px">NEW!</span>' : ''}</div>
    <div class="btn saut trans" data-bloc="SAUT">${SVG.saut}<span class="lib">JUMP</span></div>
    <div class="btn parade trans" data-bloc="PARADE">${SVG.parade}<span class="lib">BLOCK</span></div>
    <div class="btn change trans" data-bloc="CHANGER">${SVG.change}<span class="suivante" style="--cat:${suivante.cat}">${suivante.ico}</span><span class="lib">SWAP</span></div>
    <div class="btn bro" data-bloc="BRO"><span class="pile">${SVG.bro}<span class="lib dedans contour">BRO</span></span></div>
  </div>`;
}
// Grappe A3 : tir neutre, BRO en anneau
function grappeA3({ b = 0.35 } = {}) {
  return `<div class="grappe">
    <div class="btn tir trans tap" data-bloc="TIR"><span class="charge" style="--k:.62"></span><span class="pile">${ICO.blaster}<span class="lib dedans">FIRE</span></span></div>
    <div class="btn saut trans" data-bloc="SAUT">${SVG.saut}<span class="lib">JUMP</span></div>
    <div class="btn parade trans" data-bloc="PARADE">${SVG.parade}<span class="lib">BLOCK</span></div>
    <div class="btn bro trans" data-bloc="BRO" style="--b:${b}"><span class="anneau"></span><span class="pile">${SVG.bro}<span class="lib dedans">BRO</span></span></div>
  </div>`;
}
const ligne = (a, i, { choisie = false, neuf = false, cd = 0 } = {}) =>
  `<div class="ligne tap${choisie ? ' choisie' : ' trans'}${neuf ? ' arrivee' : ''}" data-bloc="arme ${i}"><span class="nom">${a.nom}</span><span class="rond" style="--cat:${a.cat}">${a.ico.replace('<svg ', '<svg class="ico" ')}${cd ? `<span class="recharge" style="--cd:${cd}"></span>` : ''}</span>${neuf ? '<span class="neuf" style="left:-8px;top:-9px">NEW!</span>' : ''}</div>`;
const armesA3 = (lignes) => `<div class="armes">${lignes.join('')}</div>`;

function page({ titre, variante, scene, corps, classes = '', style = '' }) {
  return `<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>BROSKIS · HUD ${variante} · ${titre}</title>
<link rel="stylesheet" href="commun.css">
<link rel="stylesheet" href="variante-${variante}.css">
<link rel="stylesheet" href="situations.css">
${style ? `<style>\n${style}\n</style>\n` : ''}</head>
<body class="${classes}">
<div class="scene ${scene}"></div>
<div class="hud">
  ${corps.trim()}
</div>
</body>
</html>
`;
}

// Situation 1 · la bande : trois bots, B3 visé, B1 frappe B2
const bandeCommun = (decaleCible) => `
  ${tete('1:42', [{ vies: [1, 1], cls: 'cible' }, { vies: [1, 1] }, { vies: [1, 0] }])}
  ${bulleJ1}
  ${bulleBot('bulle bot 1', 451, 124, 47)}
  ${bulleBot('bulle bot 2', 523, 140, 112, { c: '#EA792A', cls: 'secouee' })}
  <div class="saut-pct transitoire" data-bloc="+9" style="left:556px;top:98px">+9</div>
  <div class="paf transitoire" style="left:490px;top:163px">${SVG.paf}</div>
  ${bulleBot('bulle bot 3', 125, 188, 18, { cls: 'visee' })}
  <div class="vise" data-bloc="cible" data-hors-bord style="left:125px;top:${decaleCible}px">${SVG.vise}</div>
  ${joy}`;
const pages = {};
pages['A2-bande'] = page({ titre: 'la bande', variante: 'A2', scene: 'bande', corps: bandeCommun(148) + grappeA2() });
pages['A3-bande'] = page({ titre: 'la bande', variante: 'A3', scene: 'bande', corps: bandeCommun(148) + armesA3([ligne(ARMES.blaster, 1, { choisie: true }), ligne(ARMES.popper, 2, { cd: 0.4 }), ligne(ARMES.lid, 3)]) + grappeA3({ b: 0.35 }) });

// Situation 2 · le boss : barre en haut, trois crans, coup annoncé (zone rayée, « ! », BLOCK qui grossit)
const bossBarre = (l, x) => `<div class="boss-barre" data-bloc="barre du boss" style="left:${x}px">
    <div class="qui bot"><div class="portrait bot boss-tete"><img src="assets/p2.png" alt=""></div></div>
    <div class="jauge"><div class="nom">BIG ROGUE <small>PHASE 2</small></div>
      <div class="phases"><span class="phase"></span><span class="phase"></span><span class="phase finie"></span></div>
      <div class="tube" style="--l:${l}px;--v:.52"><span class="vie-boss"></span><span class="perte"></span><span class="cran" style="left:33.3%"></span><span class="cran" style="left:66.6%"></span></div></div>
  </div>`;
const bossCommun = (l, x) => `
  ${bossBarre(l, x)}
  ${bulleJ1}
  <div class="zone-danger" style="left:505px;top:250px;width:150px;height:40px"></div>
  <div class="alerte-boss transitoire" data-bloc="!" style="left:548px;top:122px">!</div>
  ${joy}`;
// A2 : le haut droit est libre, la barre se centre ; A3 : la barre se décale à gauche de la liste
pages['A2-boss'] = page({ titre: 'le boss', variante: 'A2', scene: 'boss', classes: 'parade-imminente', corps: bossCommun(340, 240) + grappeA2() });
pages['A3-boss'] = page({ titre: 'le boss', variante: 'A3', scene: 'boss', classes: 'parade-imminente', corps: bossCommun(300, 180) + armesA3([ligne(ARMES.blaster, 1, { choisie: true }), ligne(ARMES.popper, 2, { cd: 0.4 }), ligne(ARMES.lid, 3)]) + grappeA3({ b: 0.8 }) });

// Situation 3 · ramassage : le bot K.O. a lâché RUBBER DUCK, le joueur passe dessus
const koCommun = `
  ${tete('0:58', [{ vies: [1, 1] }, { vies: [0, 0], cls: 'ko' }])}
  ${bulleJ1}
  ${bulleBot('bulle bot 1', 451, 124, 47)}
  <div class="sticker au-sol" style="--cat:var(--cat-grenade);left:452px;top:334px">${ICO.canard}</div>
  ${joy}`;
pages['A2-ramassage'] = page({
  titre: 'le ramassage', variante: 'A2', scene: 'ko',
  corps: koCommun + `
  <svg class="trace" viewBox="0 0 915 412"><path d="M452 330 Q600 180 837 318"/></svg>
  <div class="sticker transitoire" data-bloc="arme ramassée" style="--cat:var(--cat-grenade);left:622px;top:252px">${ICO.canard}</div>
  <div class="etiquette transitoire" data-bloc="étiquette" style="left:622px;top:222px">+ RUBBER DUCK</div>
  <div class="ejectee transitoire" data-bloc="arme lâchée" style="--cat:var(--cat-blaster);left:684px;top:290px">${ICO.blaster}</div>
  ` + grappeA2({ main: ARMES.canard, suivante: ARMES.lid, neuf: true }),
});
pages['A3-ramassage'] = page({
  titre: 'le ramassage', variante: 'A3', scene: 'ko',
  style: `.ligne.arrivee { border: var(--trait) solid var(--alerte); background: rgba(43,29,20,.7); box-shadow: 0 0 0 var(--trait) var(--encre); }
.ligne.depart { position: absolute; right: calc(-56 * var(--u)); top: calc(162 * var(--u)); height: calc(26 * var(--u)); opacity: .5; }
.ligne.depart .rond { width: calc(22 * var(--u)); height: calc(22 * var(--u)); }
.ligne.depart .nom { text-decoration: line-through; text-decoration-thickness: calc(2 * var(--u)); }`,
  corps: koCommun + `
  <svg class="trace" viewBox="0 0 915 412"><path d="M452 330 Q560 120 800 102"/></svg>
  <div class="sticker transitoire" data-bloc="arme ramassée" style="--cat:var(--cat-grenade);left:592px;top:168px">${ICO.canard}</div>
  <div class="etiquette transitoire" data-bloc="étiquette" style="left:592px;top:138px">+ RUBBER DUCK</div>
  ` + armesA3([ligne(ARMES.blaster, 1, { choisie: true }), ligne(ARMES.canard, 2, { neuf: true }), ligne(ARMES.popper, 3, { cd: 0.4 }),
    `<div class="ligne depart transitoire" data-bloc="arme qui sort" data-hors-bord><span class="nom">${ARMES.lid.nom}</span><span class="rond" style="--cat:${ARMES.lid.cat}">${ARMES.lid.ico.replace('<svg ', '<svg class="ico" ')}</span></div>`])
    + grappeA3({ b: 0.6 }),
});

// Situation 4 · super prêt et victoire
const victoireCommun = `
  ${tete('0:31', [{ vies: [0, 0], cls: 'ko' }, { vies: [0, 0], cls: 'ko' }, { vies: [0, 0], cls: 'ko' }])}
  ${bulleJ1}
  <div class="victoire-txt transitoire" data-bloc="VICTORY" style="left:30px;top:92px">VICTORY!</div>
  ${joy}`;
pages['A2-super'] = page({
  titre: 'super prêt et victoire', variante: 'A2', scene: 'victoire', classes: 'bro-plein',
  corps: victoireCommun + `
  <div class="rayons" style="left:609px;top:212px;width:120px;height:120px"></div>
  <div class="pret transitoire" data-bloc="READY" style="left:669px;top:226px">BRO READY!</div>
  ` + grappeA2(),
});
pages['A3-super'] = page({
  titre: 'super prêt et victoire', variante: 'A3', scene: 'victoire', classes: 'bro-plein',
  corps: victoireCommun + `
  <div class="rayons" style="left:694px;top:201px;width:120px;height:120px"></div>
  <div class="pret transitoire" data-bloc="READY" style="left:754px;top:214px">BRO READY!</div>
  ` + armesA3([ligne(ARMES.blaster, 1, { choisie: true }), ligne(ARMES.popper, 2), ligne(ARMES.lid, 3)]) + grappeA3({ b: 1 }),
});

for (const [nom, html] of Object.entries(pages)) writeFileSync(join(DIR, `${nom}.html`), html);
console.log('écrit', Object.keys(pages).join(', '));
