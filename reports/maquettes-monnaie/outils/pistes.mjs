// Les pistes de monnaie : icône (viewBox 0 0 40 40), nom anglais, raison, probabilité, risque.
const E = '#2B1D14', V = '#F0E9DC', PA = '#F3E3C3', CA = '#C49A6C', L = '#FFF6DA', R = '#E0452B', RF = '#A32A17', RC = '#F5B4A4';
const FIST = 'M10 17Q10 11.5 12.5 11.5Q15 11.5 15 14Q15 10.5 17.5 10.5Q20 10.5 20 13.5Q20 10.5 22.5 10.5Q25 10.5 25 14Q25 11.5 27.5 11.5Q30.5 11.5 30.5 16V23.5Q30.5 29.5 25 29.5H16Q10 29.5 10 23.5Z';
const INOX = '#8A918F', INOXC = '#D5DDD9', INOXF = '#5F6664';

// Barrette d'agrafes vue de trois quarts : face avant en U, dessus et flanc rayés agrafe par agrafe.
const AGRAFES = (() => {
  const n = 7, dx = 18 / n, dy = -16 / n;
  let dessus = '', flanc = '';
  for (let t = 1; t < n; t++) {
    dessus += `M${4 + dx * t} ${24 + dy * t}H${16 + dx * t}`;
    flanc += `M${16 + dx * t} ${24 + dy * t}V${35 + dy * t}`;
  }
  return `<path d="M4 24L22 8H34L16 24Z" fill="${V}" stroke="${E}" stroke-width="2.2" stroke-linejoin="round"/>
    <path d="${dessus}" stroke="${INOX}" stroke-width="1.2"/>
    <path d="M16 24L34 8V19L16 35Z" fill="${INOXC}" stroke="${E}" stroke-width="2.2" stroke-linejoin="round"/>
    <path d="${flanc}" stroke="${INOX}" stroke-width="1.1"/>
    <path d="M4 24H16V35H12.8V27.2H7.2V35H4Z" fill="${INOX}" stroke="${E}" stroke-width="2.2" stroke-linejoin="round"/>
    <path d="M6 25.6H14" stroke="${L}" stroke-width="1.4" stroke-linecap="round"/>
    <path d="M24 10H32" stroke="${L}" stroke-width="1.6" stroke-linecap="round"/>`;
})();

export const PISTES = [
  {
    nom: 'SOCKS', largeurNom: 330, proba: 6,
    idee: 'Les chaussettes orphelines, arrachées aux bots.',
    pourquoi: 'Fusionner deux doublons, c’est rassembler une paire : le prix et le geste racontent la même blague. Une chaussette rayée se reconnaît à 24 px, et c’est un mot que tout le monde prononce.',
    risque: 'Moins « bagarre » que les autres : il faut les voir gicler du bot pour lire un butin, pas du linge.',
    note: 'Trou au bout du pied : la chaussette a vécu.',
    svg: `<g transform="rotate(-12 20 20)">
      <path d="M12 6H26.5V21.5C30.5 23 35 25 36.8 28.6C38.8 32.6 35.8 37.2 31 37.2H18.4C13.4 37.2 10.6 33 11.8 28.4Z" fill="${R}"/>
      <path d="M31.2 25.2C34.6 26.4 37.6 29.4 36.9 32.8C36.2 35.8 33.6 37.1 31 37.2C29.4 33.4 29.4 28.6 31.2 25.2Z" fill="${V}"/>
      <path d="M11.8 28.4C10.8 33 13.4 37.2 18.4 37.2C18.4 33.2 16.4 29.8 11.8 28.4Z" fill="${V}"/>
      <rect x="12" y="15" width="14.5" height="4" fill="${V}"/>
      <path d="M12 6H26.5V21.5C30.5 23 35 25 36.8 28.6C38.8 32.6 35.8 37.2 31 37.2H18.4C13.4 37.2 10.6 33 11.8 28.4Z" fill="none" stroke="${E}" stroke-width="2.6" stroke-linejoin="round"/>
      <rect x="10.4" y="2.4" width="17.6" height="7.4" rx="2.2" fill="${V}" stroke="${E}" stroke-width="2.6"/>
      <path d="M14.6 4.4v3.4M18 4.4v3.4M21.4 4.4v3.4M24.8 4.4v3.4" stroke="${E}" stroke-width="1.3" opacity="0.45"/>
      <path d="M15.2 22.5v4.5" stroke="${RC}" stroke-width="2.4" stroke-linecap="round"/>
      <ellipse cx="34" cy="31.6" rx="1.7" ry="1.3" fill="${E}"/></g>`,
  },
  {
    nom: 'PUNCHES', largeurNom: 400, proba: 4,
    idee: 'La carte de fidélité de la bagarre : chaque coup tamponne un poing.',
    pourquoi: '« Punch » veut dire coup de poing et trou de carte de fidélité : « 150 punches » se lit comme un prix et comme une menace. Le poing rouge est déjà le blason de la poêle.',
    risque: 'Plus abstrait qu’un objet : l’icône doit rester une marque d’encre, sinon elle passe pour le bouton d’attaque.',
    note: 'Tampon d’encre rouge sur un carton de fidélité : la même encre que le BUSTED de l’affiche.',
    svg: `<g transform="rotate(-8 20 20)">
      <rect x="3" y="4" width="34" height="32" rx="5" fill="${PA}" stroke="${E}" stroke-width="2.4"/>
      <g transform="translate(20 20.5) scale(1.18) translate(-20.25 -21.5)">
      <path d="${FIST}" fill="${R}"/>
      <rect x="15" y="28" width="10.6" height="4.6" rx="1.4" fill="${R}"/>
      <path d="M15 14.6v4.4M20 13.8v5.2M25 14.6v4.6" fill="none" stroke="${PA}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M10.4 21.2H21.6Q24.4 21.2 24.4 23.5Q24.4 25.8 21.6 25.8H10.4Z" fill="${RF}"/></g>
      <circle cx="29" cy="27" r="0.9" fill="${PA}"/><circle cx="12" cy="27.5" r="0.8" fill="${PA}"/>
      <circle cx="7.4" cy="8.4" r="1.5" fill="${E}" opacity="0.8"/></g>`,
    finApres: `<div class="carte-fid"><span class="cf-t">PUNCH CARD</span><span class="trous">${Array.from({ length: 10 }, (_, k) => `<i class="${k < 7 ? 'p' : ''}"></i>`).join('')}</span></div>`,
    css: `.carte-fid { position:absolute; left:150px; top:94px; width:170px; padding:6px 8px 8px; background:var(--papier); border:3px solid var(--encre); border-radius:8px;
      transform:rotate(-7deg); box-shadow:0 4px 0 rgba(43,29,20,0.5); display:grid; gap:5px; }
      .cf-t { font-family:var(--titre); font-size:15px; line-height:1; color:var(--p1f); }
      .trous { display:grid; grid-template-columns:repeat(5, 1fr); gap:5px; }
      .trous i { height:24px; border-radius:50%; border:2px dashed rgba(43,29,20,0.45); }
      .trous i.p { border:0; background:url('data:image/svg+xml;utf8,${encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="9 9 23 25"><g fill="#E0452B"><path d="${FIST}"/><rect x="15" y="28" width="10.6" height="4.6" rx="1.4"/></g><g fill="#A32A17"><path d="M10.4 21.2H21.6Q24.4 21.2 24.4 23.5Q24.4 25.8 21.6 25.8H10.4Z"/></g></svg>`)}') center/contain no-repeat; }`,
  },
  {
    nom: 'STAPLES', largeurNom: 392, proba: 9,
    idee: 'Des barrettes d’agrafes, qu’on dépense pour agrafer deux doublons.',
    pourquoi: 'Le prix dit le geste : on agrafe deux armes identiques pour en faire une plus forte. L’agrafeuse est déjà une arme du jeu, et la barrette en U se lit même sans couleur.',
    risque: 'Gris et petit : à 24 px, la barrette peut passer pour un aimant ou une pince, et le gris tire vers le métal générique.',
    note: 'Face avant en U : c’est elle qui dit « agrafe ».',
    svg: AGRAFES,
    deco: `<svg class="agr" style="left:18px;top:52px;transform:rotate(-30deg)" viewBox="0 0 30 14"><path d="M3 12V3H27V12" fill="none" stroke="#2B1D14" stroke-width="5" stroke-linejoin="round"/><path d="M3 12V3H27V12" fill="none" stroke="#D5DDD9" stroke-width="2" stroke-linejoin="round"/></svg>
      <svg class="agr" style="right:16px;top:82px;transform:rotate(24deg)" viewBox="0 0 30 14"><path d="M3 12V3H27V12" fill="none" stroke="#2B1D14" stroke-width="5" stroke-linejoin="round"/><path d="M3 12V3H27V12" fill="none" stroke="#D5DDD9" stroke-width="2" stroke-linejoin="round"/></svg>`,
    css: `.agr { position:absolute; width:34px; height:16px; }`,
  },
  {
    nom: 'BUTTONS', largeurNom: 400, proba: 12,
    idee: 'Les boutons de chemise qui sautent à chaque coup.',
    pourquoi: 'Le bouton qui saute de la chemise est le gag de bagarre cartoon par excellence. Rond, quatre trous, deux points de fil : lisible à toute taille et jamais pris pour une pièce.',
    risque: '« Buttons » désigne aussi les boutons de l’interface : « 150 buttons » amuse ou trouble selon le joueur.',
    note: 'Deux points de fil : une croix rouge se lirait « annuler ».',
    svg: `<circle cx="20" cy="20" r="17" fill="${R}" stroke="${E}" stroke-width="2.6"/>
      <path d="M7.4 25a13.6 13.6 0 0 0 25.2 0" fill="none" stroke="${RF}" stroke-width="3.2" stroke-linecap="round"/>
      <circle cx="20" cy="20" r="11.8" fill="none" stroke="${RF}" stroke-width="2.2"/>
      <path d="M15.6 15.6H24.4M15.6 24.4H24.4" stroke="${PA}" stroke-width="2.8" stroke-linecap="round"/>
      <circle cx="15.6" cy="15.6" r="2.6" fill="${E}"/><circle cx="24.4" cy="15.6" r="2.6" fill="${E}"/>
      <circle cx="15.6" cy="24.4" r="2.6" fill="${E}"/><circle cx="24.4" cy="24.4" r="2.6" fill="${E}"/>
      <path d="M18.2 15.6H21.8M18.2 24.4H21.8" stroke="${PA}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M9.2 14.4a12 12 0 0 1 6.2 -6.2" fill="none" stroke="${RC}" stroke-width="2.6" stroke-linecap="round"/>`,
  },
  {
    nom: 'TAPE', largeurNom: 300, proba: 16,
    idee: 'Le rouleau de gros scotch argent : la monnaie du bricolage.',
    pourquoi: 'Le scotch répare et renforce, comme les améliorations ; la fusion montre les deux armes scotchées ensemble. Le carton de victoire de l’accueil est déjà scotché.',
    risque: 'De loin, un rouleau gris rond est la piste la plus proche d’une pièce : le trou et la languette déchirée doivent rester visibles.',
    note: 'Vu de biais, avec son épaisseur : de face, le rouleau se lisait « loupe ».',
    svg: `<g transform="rotate(-10 20 20)">
      <path d="M21.5 31.6L28.5 30.8L30 37.4L28.4 36.6L27.4 39.2L25.8 37.4L24.2 39.6L23 37.6Z" fill="${INOXC}" stroke="${E}" stroke-width="2.2" stroke-linejoin="round"/>
      <ellipse cx="24" cy="18" rx="12.4" ry="15" fill="${INOX}" stroke="${E}" stroke-width="2.6"/>
      <rect x="16" y="3" width="8" height="30" fill="${INOX}"/>
      <path d="M16 3H24M16 33H24" stroke="${E}" stroke-width="2.6"/>
      <path d="M27 6.5Q33 12 32 24" fill="none" stroke="${INOXC}" stroke-width="1.6" stroke-linecap="round" opacity="0.8"/>
      <ellipse cx="16" cy="18" rx="12.4" ry="15" fill="${INOXC}" stroke="${E}" stroke-width="2.6"/>
      <ellipse cx="16" cy="18" rx="9.4" ry="11.6" fill="none" stroke="${INOX}" stroke-width="1.2"/>
      <ellipse cx="16" cy="18" rx="5.8" ry="7.2" fill="${CA}" stroke="${E}" stroke-width="2.2"/>
      <ellipse cx="16.6" cy="18" rx="3.4" ry="4.6" fill="${E}"/>
      <path d="M6.2 13a11 13 0 0 1 4.6 -7" fill="none" stroke="${L}" stroke-width="2.4" stroke-linecap="round"/></g>`,
    deco: `<svg class="ruban" viewBox="0 0 64 18" style="left:4px;top:66px;transform:rotate(-34deg)"><path d="M2 2H62L59 5.5L62 9L59 12.5L62 16H2L5 12.5L2 9L5 5.5Z" fill="#D5DDD9" stroke="#2B1D14" stroke-width="2.5" stroke-linejoin="round"/><path d="M8 7H56" stroke="#FFF6DA" stroke-width="1.6" stroke-linecap="round"/></svg><svg class="ruban" viewBox="0 0 64 18" style="right:2px;top:40px;transform:rotate(28deg)"><path d="M2 2H62L59 5.5L62 9L59 12.5L62 16H2L5 12.5L2 9L5 5.5Z" fill="#D5DDD9" stroke="#2B1D14" stroke-width="2.5" stroke-linejoin="round"/><path d="M8 7H56" stroke="#FFF6DA" stroke-width="1.6" stroke-linecap="round"/></svg>`,
    css: `.ruban { position:absolute; width:66px; height:19px; }`,
  },
  {
    nom: 'TEETH', largeurNom: 300, proba: 30,
    idee: 'Les dents que perdent les bots au tapis.',
    pourquoi: 'Le butin le plus « bagarre » qui soit, compris sans un mot. En dessin rond et propre, ça reste une blague, pas une blessure.',
    risque: 'Déjà dans tes exemples, donc probable ailleurs ; la violence perçue peut peser sur la classification des stores.',
    note: 'Piste témoin, au-dessus de 20 % : pour comparer.',
    svg: `<path d="M8.6 10.4C8.6 4.6 14.6 3.2 20 6.4C25.4 3.2 31.4 4.6 31.4 10.4C31.4 16.4 29.2 19 29.2 25C29.2 31.4 27.2 37 24.6 37C21.8 37 22 28.6 20 28.6C18 28.6 18.2 37 15.4 37C12.8 37 10.8 31.4 10.8 25C10.8 19 8.6 16.4 8.6 10.4Z" fill="${V}" stroke="${E}" stroke-width="2.6" stroke-linejoin="round"/>
      <path d="M12 12.4C12 8.6 15 7.6 17.4 8.6" fill="none" stroke="${L}" stroke-width="2.8" stroke-linecap="round"/>
      <path d="M24 9.6c2.6 2.4 4 5 4 9" fill="none" stroke="${CA}" stroke-width="2" stroke-linecap="round" opacity="0.6"/>
      <path d="M22 10.4l-1.6 3 2 1.6-1.4 3" fill="none" stroke="${E}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.6"/>`,
  },
];
