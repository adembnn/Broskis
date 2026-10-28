// Planche 5 · les tenues du héros (merch de l'imprimerie de Nigel) : comment on les gagne, à quoi elles servent.
import { page, etoile, icone, CARTONS } from './economie-commun.mjs';

// tenues-B.png : 3 tenues côte à côte (planche #12, ligne B).
const tenue = (i, h = 150) => `<div style="width:${h * 0.66}px;height:${h}px;background:url(img/tenues-B.png) ${i * 50}% 40%/${h * 1.95}px auto no-repeat"></div>`;
const base = (h = 150) => `<div style="width:${h * 0.62}px;height:${h}px;background:url(img/heros-B.png) 14% 40%/${h * 1.95}px auto no-repeat"></div>`;
const vide = (txt, h = 150) => `<div style="width:${h * 0.62}px;height:${h}px;border:3px dashed rgba(43,29,20,.6);border-radius:12px;display:grid;place-items:center;text-align:center;font-family:var(--titre);font-size:${h / 9}px;padding:4px;background:rgba(255,246,218,.5)">${txt}</div>`;

const TENUES = [
  { vis: base(), nom: 'THE LOCAL KID', comment: 'Au départ' },
  { vis: tenue(0), nom: 'MISPRINT TEE', comment: `${etoile(20)} 8 étoiles · le t-shirt où Nigel a imprimé « BROSKY »` },
  { vis: tenue(1), nom: 'POSTER KID', comment: `${etoile(20)} 16 étoiles · une combinaison en affiches invendues` },
  { vis: tenue(2), nom: 'STAR TRACKSUIT', comment: `${etoile(20)} 24 étoiles · le survêtement à étoiles autocollantes` },
  { vis: vide('I SURVIVED GARY'), nom: 'GARY TEE', comment: 'Boss du chapitre 1 battu · imprimé dans la nuit' },
  { vis: vide('RINK RAT KIT'), nom: 'RINK RAT KIT', comment: 'Boss du chapitre 2 battu · genouillères et casque de roller sur le masque' },
];

const piste = `<div style="position:relative;height:146px;margin:12px 20px 0">
  <div style="position:absolute;left:0;right:0;top:94px;height:22px;border:3px solid var(--encre);border-radius:12px;background:#fff;overflow:hidden"><div style="width:43%;height:100%;background:var(--alerte)"></div></div>
  <div style="position:absolute;left:43%;top:122px;transform:translateX(-50%);font-family:var(--titre);font-size:18px">13</div>
  ${[[0, '0'], [8, '8'], [16, '16'], [24, '24'], [30, '30']].map(([v, t]) => `<div style="position:absolute;left:${(v / 30) * 100}%;top:122px;transform:translateX(-50%);font-size:13px;font-weight:900;opacity:.7">${v === 0 || v === 30 ? t : ''}</div>`).join('')}
  ${[[8, 0], [16, 1], [24, 2]].map(([v, i]) => `<div style="position:absolute;left:${(v / 30) * 100}%;top:0;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center">
    <div style="width:58px;height:58px;border:3px solid var(--encre);border-radius:12px;background:var(--vinyle);overflow:hidden;${v > 13 ? 'filter:grayscale(1) brightness(.55)' : ''}">${tenue(i, 88).replace('<div style="', '<div style="margin:-12px 0 0 -2px;')}</div>
    <div style="margin-top:2px">${etoile(22)}<b style="font-family:var(--titre);font-weight:400">${v}</b></div></div>`).join('')}
</div>`;

const GAGNER = [
  { l: 'A', nom: 'Les paliers d’étoiles', reco: true, vis: `<div style="display:flex;align-items:center;gap:6px">${etoile(30)}<b class="en" style="font-size:22px">× 8</b><span class="en" style="font-size:24px;color:var(--p1)">›</span>${tenue(0, 80)}</div>`,
    pour: 'Donne un but aux étoiles et à rejouer un combat ; tout se gagne en jouant bien.', contre: 'Le joueur moyen (2 étoiles par combat, 20 au total) n’a pas la 3ᵉ tenue.' },
  { l: 'B', nom: 'Le t-shirt du boss', reco: true, vis: `<div style="display:flex;align-items:center;gap:6px"><span class="en" style="font-size:18px">BEAT GARY</span><span class="en" style="font-size:24px;color:var(--p1)">›</span>${vide('I SURVIVED GARY', 80)}</div>`,
    pour: 'Le souvenir du boss, imprimé par Nigel : « le merch de l’exploit ». Garanti à tous.', contre: 'Une tenue par boss : 2 modèles en plus, garçon et fille.' },
  { l: 'C', nom: 'Le stand de merch', vis: `<div style="display:flex;align-items:center;gap:6px">${icone('tape', 34)}<b class="en" style="font-size:22px">300</b><span class="en" style="font-size:24px;color:var(--p1)">›</span>${tenue(1, 80)}</div>`,
    pour: 'On choisit sa tenue ; la monnaie a un 2ᵉ usage quand les fusions sont faites.', contre: 'Deux endroits où dépenser : les tenues volent le scotch des armes (R10 : une seule dépense).' },
  { l: 'D', nom: 'Au fond d’un carton', vis: `<div style="display:flex;align-items:center;gap:6px">${CARTONS.carton(70)}<span class="en" style="font-size:24px;color:var(--p1)">›</span><span class="en" style="font-size:30px">?</span>${tenue(2, 80)}</div>`,
    pour: 'Une vraie surprise dans le bac des objets trouvés.', contre: 'Du hasard sur un objet désiré : le mécanisme des coffres payants, sans le paiement. Mauvais signal pour 13 ans et plus.' },
  { l: 'E', nom: 'Les exploits', vis: `<div style="display:flex;align-items:center;gap:6px"><span class="en" style="font-size:17px;max-width:110px;line-height:1.1">PARRY 25 SHOTS</span><span class="en" style="font-size:24px;color:var(--p1)">›</span>${vide('RETURN TO SENDER', 80)}</div>`,
    pour: 'Chaque tenue raconte un geste ; pousse à essayer toutes les mécaniques.', contre: 'Une liste de défis à afficher quelque part : un écran de plus.' },
  { l: 'F', nom: 'La tenue du perdant', vis: `<div style="display:flex;align-items:center;gap:6px"><span class="en" style="font-size:17px;max-width:110px;line-height:1.1">LOSE 3 FIGHTS</span><span class="en" style="font-size:24px;color:var(--p1)">›</span>${vide('BOOKED TO LOSE (RETIRED)', 80)}</div>`,
    pour: 'Le thème du jeu en une tenue : on te paie pour perdre, on t’habille pour perdre. Console celui qui bloque.', contre: 'Récompenser la défaite peut se lire « perds exprès » ; à garder comme blague unique.' },
];

const option = (o) => `<div class="carte${o.reco ? ' reco' : ''}">${o.reco ? '<div class="reco-tag">ma reco</div>' : ''}
  <div><span class="lettre">${o.l}</span><span class="nom" style="font-size:24px">${o.nom}</span></div>
  <div style="height:96px;display:flex;align-items:center;margin:6px 0">${o.vis}</div>
  <span class="lbl">POUR</span><p class="p">${o.pour}</p><span class="lbl">CONTRE</span><p class="p">${o.contre}</p></div>`;

const SERVIR = [
  ['Nigel t’annonce autrement', 'Chaque tenue a sa réplique d’entrée : « In the POSTER suit… made of POSTERS… THE POSTER KID! ». Une ligne enregistrée par tenue.', true],
  ['Les fans en carton portent ton merch', 'Les silhouettes des gradins brandissent la pancarte de ta tenue. Peu coûteux : ce sont des images plates.', true],
  ['Ton affiche change', 'La route et l’affiche du boss te montrent dans ta tenue.', true],
  ['Rien d’autre : du look seul', 'Aucun effet sur le combat : personne n’est obligé de porter une tenue qu’il n’aime pas.', true],
  ['Un petit bonus (+10 % de scotch)', 'Écarté : il force à porter la tenue « rentable » et touche l’équilibre.', false],
];

export default page('BROSKIS · #17 · Tenues', `
<h1>5 · Les tenues : le merch bricolé de l’imprimerie de Nigel</h1>
<p class="sous">Fiche #12 : un seul héros, The Local Kid, fille ou garçon. Ses tenues sont le merch que Nigel imprime dans sa boutique, et chacune garde le sweat rouge ou le masque. Ici : comment on les gagne et à quoi elles servent. Les images viennent de la planche #12 (direction B) ; les tenues de boss n’ont pas encore d’image.</p>
<div class="principe">Maquette de principe : rien de visuel n’est retenu</div>
<div class="carte reco" style="padding:18px 22px"><div class="reco-tag">ma reco : 6 tenues en v1 (A + B)</div>
  <div style="display:flex;justify-content:space-between">${TENUES.map((t) => `<div style="display:flex;flex-direction:column;align-items:center;width:230px;text-align:center;gap:4px">
    <div style="height:154px;display:flex;align-items:flex-end">${t.vis}</div><div class="en" style="font-size:20px">${t.nom}</div><div style="font-size:14px">${t.comment}</div></div>`).join('')}</div>
  <div class="t" style="font-size:22px;margin-top:16px">La jauge d’étoiles (écran du vestiaire), 13 étoiles sur 30</div>${piste}
</div>
<div class="t" style="font-size:30px;margin:28px 0 14px">Comment on gagne une tenue : 6 façons</div>
<div class="grille" style="grid-template-columns:repeat(3,1fr)">${GAGNER.map(option).join('')}</div>
<div class="carte" style="margin-top:28px"><div class="t" style="font-size:26px;margin-bottom:6px">À quoi elles servent : 5 effets possibles (ma reco : les 4 premiers ensemble)</div>
  <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:16px">${SERVIR.map(([t, d, ok]) => `<div style="border:3px solid var(--encre);border-radius:12px;padding:10px 12px;background:${ok ? 'var(--vinyle)' : '#D8C3A3'};${ok ? '' : 'opacity:.8'}">
    <div class="en" style="font-size:19px;line-height:1.1;margin-bottom:4px">${ok ? '✔ ' : '✘ '}${t}</div><div style="font-size:14.5px">${d}</div></div>`).join('')}</div>
  <div class="nigel" style="margin-top:14px;max-width:900px"><b>NIGEL</b>“From the back of my print shop… wearing ZERO percent cotton… THE POSTER KIIID!”</div>
</div>
<p class="refs"><b>Chez les autres :</b> Fall Guys, des tenues sans effet de jeu gagnées par un rang qui ne redescend jamais (Crown Rank) ; Brawl Stars, des skins sans effet ; Smash, des costumes alternatifs dès le départ ; Shadow Fight 2, des armures qui changent les stats (ce qu’on écarte). Coût : chaque tenue est un modèle 3D sur le squelette KayKit, en version fille et garçon (fiche #12) : 6 tenues = 10 modèles en plus du héros.</p>
`);
