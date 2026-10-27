// Catalogue de travail de la fiche #15. Les 8 premières armes viennent de src/gameplay/catalogue/armes.ts (catégorie, trait réels).
// Les 12 suivantes sont des PROPOSITIONS : noms de travail, catégorie et trait à valider (rien n'est retenu).
// t = rareté de travail (1 Common, 2 Rare, 3 Epic, 4 Legendary) ; v = salle d'origine dans le lore A.
const W = [
  { id: 'duck', n: 'Quack Attack', cat: 'grenade', tr: 'bouncy', t: 1, v: 'hall', have: 1 },
  { id: 'pan', n: 'Pan of Steel', cat: 'shield', tr: 'loud', t: 1, v: 'hall', have: 1 },
  { id: 'baguette', n: 'Crust Buster', cat: 'blaster', tr: 'split', t: 2, v: 'hall', have: 1 },
  { id: 'phone', n: 'Doom Scroller', cat: 'grenade', tr: 'explosive', t: 3, v: 'gym', have: 1 },
  { id: 'banana', n: 'Boomernana', cat: 'throwable', tr: 'slippery', t: 1, v: 'gym', have: 1 },
  { id: 'chair', n: 'Spin Blocker', cat: 'shield', tr: 'slippery', t: 2, v: 'gym', have: 1 },
  { id: 'stapler', n: 'Crimson Clincher', cat: 'blaster', tr: 'sticky', t: 2, v: 'gym', have: 1 },
  { id: 'gnome', n: 'Gnome Wrecker', cat: 'throwable', tr: 'heavy', t: 2, v: 'gym', have: 1 },
  // propositions, salle du gymnase (chapitre 1, Millbrook)
  { id: 'whistle', n: 'Ref Whistle', cat: 'blaster', tr: 'loud', t: 1, v: 'gym', c14: 0 },
  { id: 'tray', n: 'Lunch Tray', cat: 'shield', tr: 'bouncy', t: 1, v: 'gym', c14: 1 },
  { id: 'ball', n: 'Air Ball', cat: 'throwable', tr: 'bouncy', t: 1, v: 'gym', c14: 0 },
  { id: 'trophy', n: 'Participation Trophy', cat: 'throwable', tr: 'healing', t: 3, v: 'gym', c14: 0 },
  { id: 'extinguisher', n: 'Foam Party', cat: 'blaster', tr: 'slippery', t: 2, v: 'gym', c14: 1 },
  // propositions, salle des fêtes (chapitre 2, Port Gullet)
  { id: 'bingo', n: 'Lucky Number', cat: 'grenade', tr: 'split', t: 2, v: 'hall', c14: 1 },
  { id: 'stamp', n: 'Paid in Full', cat: 'throwable', tr: 'sticky', t: 1, v: 'hall', c14: 1 },
  { id: 'ladle', n: 'Soup’s On', cat: 'blaster', tr: 'loud', t: 1, v: 'hall', c14: 0 },
  { id: 'disco', n: 'Saturday Night', cat: 'grenade', tr: 'explosive', t: 3, v: 'hall', c14: 0 },
  { id: 'table', n: 'Folding Table', cat: 'shield', tr: 'heavy', t: 3, v: 'hall', c14: 0 },
  // armes de boss (lore A)
  { id: 'hubcap', n: 'Hubcap Halo', cat: 'throwable', tr: 'boomerang', t: 4, v: 'boss1', c14: 1 },
  { id: 'gravy', n: 'The Gravy Boat', cat: 'grenade', tr: 'slippery', t: 4, v: 'boss2', c14: 1 },
];
const VENUE = { gym: 'Gymnase de Millbrook (chap. 1)', hall: 'Salle des fêtes de Port Gullet (chap. 2)', boss1: 'Boss 1 · Big Bill Tornado', boss2: 'Boss 2 · Captain Keelhaul' };
const CAT = { blaster: 'Tir', grenade: 'Grenade', throwable: 'Lancer', shield: 'Bouclier' };

// Glyphes de traits (viewBox 24), dessinés pour la maquette de principe.
const GL = {
  bouncy: '<path d="M3 18 Q8 4 12 18 Q16 4 21 18" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
  sticky: '<path d="M12 3 C12 3 5 11 5 15 a7 7 0 0 0 14 0 C19 11 12 3 12 3z" fill="currentColor"/>',
  explosive: '<path d="M12 1l3 7 7-3-3 7 6 3-7 2 2 7-6-4-5 5-1-7-6-1 5-5-4-6 7 2z" fill="currentColor"/>',
  heavy: '<path d="M7 5h10l4 15H3z" fill="currentColor"/>',
  healing: '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z" fill="currentColor"/>',
  split: '<path d="M12 21V12M12 12L5 4M12 12l7-8" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/>',
  slippery: '<path d="M2 8q5-5 10 0t10 0M2 15q5-5 10 0t10 0" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
  loud: '<path d="M3 9h4l6-5v16l-6-5H3zM16 8q3 4 0 8M19 5q6 7 0 14" fill="currentColor" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
  boomerang: '<path d="M4 20 C4 8 12 4 21 5 C14 8 11 13 12 20z" fill="currentColor"/>',
  bait: '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="12" cy="12" r="3.5" fill="currentColor"/>',
  pinball: '<circle cx="6" cy="18" r="3.5" fill="currentColor"/><path d="M8 16l8-8M13 5l5 1 1 5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>',
  crowd: '<path d="M2 20c0-5 4-7 6-7s6 2 6 7zM12 20c0-4 3-6 5-6s5 2 5 6z" fill="currentColor"/><circle cx="8" cy="8" r="3.2" fill="currentColor"/><circle cx="17" cy="9" r="2.8" fill="currentColor"/>',
};
const gl = (k) => `<svg class="gl" viewBox="0 0 24 24">${GL[k]}</svg>`;
const TRAIT_TXT = {
  bouncy: 'rebondit 2 fois de plus', sticky: 'colle, explose après 0,5 s', explosive: 'rayon +2,5 m', heavy: 'recul ×1,6, vol ×0,7',
  healing: 'vole 35 % des dégâts', split: '2 éclats à 40 %', slippery: 'sol glissant 2,5 s', loud: 'ralenti 0,22 s', boomerang: 'revient vers le lanceur (NOUVEAU)',
};

function carte(w, o = {}) {
  const img = w.have ? `<img src="img/${w.id}.png" alt="">` : `<div class="vide">à modéliser</div>`;
  return `<div class="carte cat-${w.cat} ${w.have ? '' : 'ph'}">${img}<div class="n">${w.n}</div><div class="m">${CAT[w.cat]} · ${gl(w.tr)} ${w.tr}</div></div>`;
}
const $ = (s) => document.querySelector(s);
