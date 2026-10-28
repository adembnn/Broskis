// Planche 1 · la monnaie : 6 pistes ancrées dans le lore A (Tuesday Night Territory).
import { page, icone, pill } from './economie-commun.mjs';

const PISTES = [
  { k: 'tape', nom: 'TAPE', reco: true,
    objet: 'Le rouleau de gaffer gris du camion de l’équipe.',
    gagne: 'Nigel n’a pas d’argent : il paie en rouleaux du camion. Fin de combat, cartons.',
    depense: 'Scotcher deux doublons ensemble : c’est l’amélioration.',
    colle: 'Le prix et le geste sont le même objet, et le scotch se voit déjà sur les armes du style D. On achète ce qu’on voit.',
    risque: 'Gris et rond : de loin, proche d’une pièce. Garder la languette déchirée et la vue de biais.',
    nigel: 'No cash tonight, kid. Take the TAPE. Tape is FOREVER.' },
  { k: 'comps', nom: 'COMPS',
    objet: 'Les invitations gratuites que Nigel imprime lui-même.',
    gagne: 'Ta paie du soir : des places gratuites pour le spectacle où tu te bats.',
    depense: 'Les échanger contre du scotch et des doublons à la table de l’équipe.',
    colle: 'Sort de l’imprimerie de Nigel, comme tout l’imprimé du jeu. Jaune et rectangulaire : se lit à 24 px, jamais pris pour une pièce.',
    risque: 'Le ticket est la monnaie de toutes les fêtes foraines, et « payer en invitations pour scotcher une poêle » se raconte en deux temps.',
    nigel: 'Your pay tonight: FREE ENTRY to your own show! You’re WELCOME.' },
  { k: 'bolts', nom: 'BOLTS',
    objet: 'Les boulons qui sautent du ring monté à la main.',
    gagne: 'Pendant le combat : le décor qui casse en crache, tu les ramasses en courant.',
    depense: 'Boulonner une arme sur sa copie pour la renforcer.',
    colle: 'Le gain se voit en plein combat (le décor qui casse paie), et le ring mal vissé est une règle du monde.',
    risque: 'Métal gris, lecture « bricolage » générique. Le chapitre 2 n’a pas de ring : il faut une autre source de boulons.',
    nigel: 'That bolt held the ring TOGETHER. Keep it. Ring’s fine. Probably.' },
  { k: 'pops', nom: 'POPS',
    objet: 'Au catch, un « pop » est la clameur du public.',
    gagne: 'Par les beaux gestes : parade parfaite, deux bots qui se touchent, BRO SMASH.',
    depense: 'Améliorer les armes.',
    colle: 'Paie le style, pas le temps passé. Quatorze spectateurs qui font « pop », c’est la blague du jeu.',
    risque: 'Abstrait : un effet de BD, pas un objet qu’on ramasse. Fait doublon avec des étoiles qui mesureraient aussi le style.',
    nigel: 'Did you HEAR that pop?! All fourteen of them! FOURTEEN!' },
  { k: 'gas', nom: 'GAS MONEY',
    objet: 'L’enveloppe marquée GAS que Nigel tend après chaque soir.',
    gagne: 'Une enveloppe par combat gagné, plus grosse contre un boss.',
    depense: 'Améliorer les armes (ou, dans la fiction, faire rouler le van).',
    colle: 'Raconte la route de l’accueil et la tournée fauchée.',
    risque: 'Des billets : brouille « argent du jeu » et vrai argent dans un jeu sans achat. Et l’essence ne dit rien de l’amélioration.',
    nigel: 'Gas money! Don’t spend it on gas. Gas is for QUITTERS.' },
  { k: 'quarters', nom: 'QUARTERS', temoin: true,
    objet: 'Les pièces de 25 cents du distributeur de sodas.',
    gagne: 'Fin de combat.',
    depense: 'Améliorer les armes.',
    colle: 'Lisible par tout le monde, aucun effort d’apprentissage.',
    risque: 'La pièce est la monnaie de tous les jeux : rien de Broskis dedans. Piste témoin, pour comparer.',
    nigel: 'Two quarters! That’s a whole SODA, kid.' },
];

const carte = (p, i) => `
<div class="carte${p.reco ? ' reco' : ''}" style="display:grid;grid-template-columns:150px 1fr;gap:4px 16px">
  ${p.reco ? '<div class="reco-tag">ma reco</div>' : ''}
  <div style="grid-row:span 2;display:flex;flex-direction:column;align-items:center;gap:10px;padding-top:4px">
    <div style="width:128px;height:128px;display:grid;place-items:center;background:var(--vinyle);border:3px solid var(--encre);border-radius:20px">${icone(p.k, 104)}</div>
    <div style="display:flex;gap:10px;align-items:flex-end">${icone(p.k, 48)}${icone(p.k, 24)}</div>
    ${pill(p.k, '1,240', 30)}
    <div style="font-size:12.5px;text-align:center;opacity:.8">104 · 48 · 24 px, puis le compteur de l’accueil</div>
  </div>
  <div>
    <div><span class="lettre">${String.fromCharCode(65 + i)}</span><span class="nom">${p.nom}</span>${p.temoin ? ' <span style="font-size:14px;opacity:.75">(témoin évident)</span>' : ''}</div>
    <div style="font-size:16.5px;margin-top:2px">${p.objet}</div>
    <span class="lbl">D’OÙ ÇA VIENT</span><p class="p">${p.gagne}</p>
    <span class="lbl">OÙ ÇA PART</span><p class="p">${p.depense}</p>
    <span class="lbl">POURQUOI ÇA COLLE</span><p class="p">${p.colle}</p>
    <span class="lbl">RISQUE</span><p class="p">${p.risque}</p>
  </div>
  <div class="nigel" style="grid-column:2"><b>NIGEL</b>“${p.nigel}”</div>
</div>`;

export default page('BROSKIS · #17 · Monnaie', `
<h1>1 · La monnaie : 6 pistes dans le monde de Nigel</h1>
<p class="sous">Une seule monnaie, dépensée à un seul endroit : l’amélioration des armes par la fusion des doublons. Chaque piste dit ce qu’est l’objet, d’où il vient, où il part, et la réplique de Nigel qui l’annonce (en anglais, comme en jeu). Les icônes sont dessinées à la main pour comparer les idées, pas pour être gardées.</p>
<div class="principe">Maquette de principe : rien de visuel n’est retenu</div>
<div class="grille" style="grid-template-columns:repeat(3,1fr)">${PISTES.map(carte).join('')}</div>
<p class="refs"><b>Chez les autres :</b> Clash Royale et Brawl Stars dépensent l’or surtout en améliorations ; Fall Guys a retiré ses Crowns comme monnaie (converties en Kudos, puis Show-Bucks) pour n’en garder qu’un rang d’honneur ; R10 : une monnaie par horizon de décision, sinon le joueur se perd. La piste TAPE reprend l’idée de la « table du gaffer » du lore A (bible 02, §8) en la fusionnant avec la monnaie.</p>
`);
