// Planche 3 · les cartons LOST & FOUND : contenu, délais, arrivée.
import { page, icone, pill, etoile, carton, CARTONS, ARME } from './economie-commun.mjs';

const TIERS = [
  { k: 'shoebox', nom: 'SHOEBOX', duree: '15 min', contenu: '2 copies · +20', note: 'Le tout premier s’ouvre en 10 s : c’est le tutoriel du carton.' },
  { k: 'carton', nom: 'CARTON', duree: '1 h', contenu: '3 copies dont 1 Rare au moins · +40', note: 'Le carton standard du bac des objets trouvés.' },
  { k: 'gros', nom: 'BIG CARTON', duree: '3 h', contenu: '4 copies dont 1 Epic au moins · +80', note: 'Pour les chapitres suivants : absent des 10 combats du test.' },
  { k: 'boss', nom: 'BOSS CARTON', duree: '3 h', contenu: '4 copies dont 1 Epic au moins · +100', note: 'Après un boss. L’arme du boss, elle, est donnée tout de suite, hors carton.' },
];

const tier = (t) => `<div style="display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px">
  <div style="height:150px;display:flex;align-items:flex-end">${CARTONS[t.k](t.k === 'shoebox' ? 150 : 170)}</div>
  <div class="en" style="font-size:24px">${t.nom}</div>
  <div style="display:inline-flex;gap:6px;align-items:center;background:var(--encre);color:var(--vinyle);border-radius:999px;padding:3px 14px;font-family:var(--titre);font-size:20px">⏱ ${t.duree}</div>
  <div style="font-size:15.5px;font-weight:900;display:flex;gap:6px;align-items:center">${t.contenu.replace('+', '')} ${icone('tape', 20)}</div>
  <div style="font-size:14px;max-width:260px">${t.note}</div></div>`;

// Petite route : nœuds avec un carton au-dessus.
const route = (cartons, extra = '') => `<div style="position:relative;height:84px;width:100%">
  <div style="position:absolute;left:0;right:0;top:56px;height:10px;background:#E8C07F;border:3px solid var(--encre);border-radius:6px"></div>
  ${cartons.map((c, i) => `<div style="position:absolute;left:${6 + i * 20}%;top:46px;width:28px;height:28px;border-radius:50%;background:var(--vinyle);border:3px solid var(--encre);font-family:var(--titre);font-size:15px;display:grid;place-items:center">${i + 1}</div>
    <div style="position:absolute;left:${3 + i * 20}%;top:0">${CARTONS[c](52)}</div>`).join('')}${extra}</div>`;

const slot = (inner, style = '') => `<div style="width:64px;height:58px;border:3px dashed rgba(43,29,20,.55);border-radius:10px;display:grid;place-items:center;${style}">${inner}</div>`;

const ARRIVEES = [
  { l: 'A', nom: 'Posés sur la route', reco: true,
    vis: route(['shoebox', 'shoebox', 'carton', 'shoebox', 'boss']),
    pour: 'Chaque combat montre son carton avant qu’on le joue (le « ruban défilable » de R8). Si les 2 places sont pleines, le carton attend sur la route : jamais perdu.',
    contre: 'Aucune surprise sur l’arrivée : la surprise reste dans le contenu.' },
  { l: 'B', nom: 'Chaque victoire, s’il y a de la place',
    vis: `<div style="display:flex;gap:10px;align-items:center">${slot(CARTONS.carton(50))}${slot(CARTONS.shoebox(50))}<span class="en" style="font-size:26px;color:var(--p1)">+</span><div style="position:relative">${CARTONS.carton(56)}<svg viewBox="0 0 40 40" style="position:absolute;inset:0;width:100%;height:100%"><path d="M6 6L34 34M34 6L6 34" stroke="#E0452B" stroke-width="6" stroke-linecap="round"/></svg></div><span style="font-size:13px">places pleines : perdu</span></div>`,
    pour: 'Le modèle de Clash Royale, connu des joueurs.',
    contre: 'Un carton perdu parce qu’on a trop bien joué : la pire sensation pour un test de 10 combats.' },
  { l: 'C', nom: 'Seulement à 3 étoiles',
    vis: `<div style="display:flex;gap:8px;align-items:center">${etoile(34)}${etoile(34)}${etoile(34)}<span class="en" style="font-size:26px;color:var(--p1)">›</span>${CARTONS.carton(60)}</div>`,
    pour: 'Récompense la maîtrise ; donne un vrai poids aux étoiles.',
    contre: 'Le débutant n’a presque jamais de carton, donc presque jamais de fusion. Double peine.' },
  { l: 'D', nom: 'Porté par un bot',
    vis: `<div style="display:flex;gap:10px;align-items:flex-end"><div style="position:relative;width:70px;height:84px"><img src="../../maquettes-accueil/img/p-barbarian-corps.png" style="height:84px;filter:brightness(.25)"><div style="position:absolute;right:-6px;top:20px">${CARTONS.shoebox(46)}</div></div>
      <span style="font-size:14px;max-width:170px">Un bot de la bande porte le carton sur le dos. Mis K.O. en premier : il le lâche. Sinon, une shoebox.</span></div>`,
    pour: 'Le butin se gagne en combat, sous les yeux : choix tactique (qui viser d’abord).',
    contre: 'Ajoute une règle au combat ; un débutant ne la verra pas. Silhouette provisoire.' },
  { l: 'E', nom: 'Le carton du mardi',
    vis: `<div style="display:flex;gap:10px;align-items:center"><div style="width:70px;border:3px solid var(--encre);border-radius:8px;background:#fff;text-align:center;overflow:hidden"><div style="background:var(--p1);color:#fff;font-family:var(--titre);font-size:15px">TUE</div><div class="en" style="font-size:30px">27</div></div><span class="en" style="font-size:26px;color:var(--p1)">›</span>${CARTONS.carton(60)}<span style="font-size:13px;max-width:120px">1 carton gratuit par jour réel</span></div>`,
    pour: 'Une raison simple de revenir le lendemain (J1 du test Voodoo).',
    contre: 'Lie la progression à l’heure, pas au jeu ; une série à entretenir pousse à revenir par crainte de perdre (R10 déconseille).' },
  { l: 'F', nom: 'Le chariot du concierge',
    vis: `<div style="display:flex;gap:10px;align-items:center"><svg viewBox="0 0 60 60" width="60"><path d="M30 4V30" stroke="#8A5A2B" stroke-width="4"/><path d="M14 26H46L42 50H18Z" fill="#F7C325" stroke="#2B1D14" stroke-width="3" stroke-linejoin="round"/><path d="M18 34H42" stroke="#2B1D14" stroke-width="2"/><circle cx="20" cy="54" r="4" fill="#2B1D14"/><circle cx="40" cy="54" r="4" fill="#2B1D14"/></svg>${CARTONS.carton(56)}<span style="font-size:13.5px;max-width:200px">Après la cloche, le concierge traverse l’arène avec son chariot : touche le carton avant qu’il sorte (3 s).</span></div>`,
    pour: 'Un petit moment de jeu après la victoire, drôle et tactile.',
    contre: 'Rater son carton à cause de 3 secondes de réflexe : frustration gratuite.' },
];

const option = (o) => `<div class="carte${o.reco ? ' reco' : ''}">${o.reco ? '<div class="reco-tag">ma reco</div>' : ''}
  <div><span class="lettre">${o.l}</span><span class="nom" style="font-size:24px">${o.nom}</span></div>
  <div style="height:96px;display:flex;align-items:center;margin:6px 0">${o.vis}</div>
  <span class="lbl">POUR</span><p class="p">${o.pour}</p><span class="lbl">CONTRE</span><p class="p">${o.contre}</p></div>`;

const etiquette = `<div style="position:relative;width:440px;height:300px;margin-top:8px">
  <div style="position:absolute;left:0;top:0">${carton({ W: 70, H: 54, D: 30, etiquette: null, largeur: 380 })}</div>
  <div style="position:absolute;left:62px;top:118px;width:236px;background:#FFF6DA;border:3px solid var(--encre);border-radius:4px;padding:8px 12px;transform:rotate(-3deg);box-shadow:0 4px 0 rgba(43,29,20,.35);font-family:var(--titre);font-size:19px;line-height:1.25">
    <div style="font-size:15px;opacity:.75">LOST &amp; FOUND · MILLBROOK GYM</div>
    <div style="display:flex;align-items:center;gap:8px"><img src="${ARME('stapler')}" style="height:30px"> 2 × STAPLER</div>
    <div style="display:flex;align-items:center;gap:8px"><img src="${ARME('rubber-duck')}" style="height:30px"> 1 × RUBBER DUCK</div>
    <div style="display:flex;align-items:center;gap:8px"><span style="width:30px;text-align:center;font-size:24px">?</span> 1 × ???</div>
    <div style="display:flex;align-items:center;gap:8px">${icone('tape', 28)} +40</div>
    <div class="tape" style="left:-14px;top:-12px;width:64px;height:20px;transform:rotate(-30deg)"></div>
  </div></div>`;

const barre = `<div class="ecran" style="height:150px;width:832px">
  <div style="position:absolute;left:0;right:0;top:0;height:14px;background:#B9864A"></div>
  <div style="position:absolute;left:24px;top:28px;font-size:14px;font-weight:900;width:200px">Bas de l’accueil (la route), à droite du gros PLAY</div>
  <div style="position:absolute;left:250px;top:18px;display:flex;gap:18px;align-items:flex-end">
    <div style="text-align:center">${CARTONS.carton(96)}<div style="margin-top:4px;background:var(--encre);color:var(--vinyle);border-radius:999px;font-family:var(--titre);font-size:19px;padding:1px 12px">0:42:10</div></div>
    <div style="text-align:center;filter:drop-shadow(0 0 10px rgba(247,195,37,.95))">${CARTONS.shoebox(96)}<div class="bouton" style="margin-top:4px;font-size:19px;height:30px;padding:0 14px;border-radius:999px;box-shadow:0 3px 0 var(--encre)">OPEN!</div></div>
    <div style="align-self:center;margin-left:14px;background:var(--papier);border:3px solid var(--encre);border-radius:10px;padding:6px 12px;font-size:15px;font-weight:900;max-width:260px;transform:rotate(-2deg)">${CARTONS.gros(44)} <span class="en" style="font-size:18px">+1 waiting on the road</span></div>
  </div></div>`;

export default page('BROSKIS · #17 · Cartons', `
<h1>3 · Les cartons « LOST &amp; FOUND » : ce qu’il y a dedans, combien de temps, d’où ils viennent</h1>
<p class="sous">Après chaque soir, tu repars avec le bac des objets trouvés de la salle. Le concierge ne le rend qu’à la fin de son service : c’est l’ouverture différée (lore A, §9). 2 places dans le van. Un carton contient des <b>copies d’armes que tu as déjà</b> (de quoi fusionner) et du scotch ; une case « ??? » cache une arme de la salle que tu n’as pas encore : toujours dans un carton, une fois sur quatre dans une shoebox (environ 6 armes neuves sur les 10 combats).</p>
<div class="principe">Maquette de principe : rien de visuel n’est retenu</div>
<div class="carte reco" style="padding:20px 24px"><div class="reco-tag">ma reco : 3 tailles en v1, une 4ᵉ plus tard</div>
  <div style="display:flex;justify-content:space-around;align-items:flex-start">${TIERS.map(tier).join('')}</div>
  <p class="p" style="margin-top:14px;text-align:center"><b>Les copies tombent surtout parmi les armes jouées au combat d’avant</b> : le concierge retrouve ce que tu as lancé. Tes armes préférées montent donc en premier.</p>
</div>
<div style="display:grid;grid-template-columns:470px 1fr;gap:26px;margin-top:28px;align-items:start">
  <div class="carte reco"><div class="reco-tag">ma reco</div><div class="t" style="font-size:24px">L’étiquette du concierge</div>
    <p class="p">Le contenu est écrit sur le carton, sauf une case. On sait ce qu’on attend : l’attente devient un rendez-vous (« demain, ma 2ᵉ agrafeuse »), pas un tirage au sort.</p>
    ${etiquette}
    <p class="p" style="font-size:14.5px">Autres façons : <b>B</b> surprise totale (Clash Royale) ; <b>C</b> seules les chances affichées. Les chances de chaque carton restent lisibles d’un toucher, même sans achat (Google Play les exige pour un coffre payant).</p></div>
  <div>
    <div class="t" style="font-size:24px;margin-bottom:8px">Les 2 places, sur l’accueil</div>${barre}
    <div class="carte" style="margin-top:22px"><div class="t" style="font-size:24px">Les règles du minuteur (ma reco)</div>
      <p class="p">• <b>Un seul carton se déballe à la fois</b>, on le lance d’un toucher (Clash Royale) ; l’autre attend.</p>
      <p class="p">• <b>Chaque combat joué, gagné ou perdu, retire 15 min</b> au carton en cours : « le concierge se dépêche quand le show est bon ». Jouer accélère, payer n’existe pas.</p>
      <p class="p">• Aucun moyen d’ouvrir plus vite contre de l’argent, des pubs ou une 2ᵉ monnaie. Jamais.</p>
      <p class="p">• Sur les 10 combats : 5 shoebox, 3 cartons, 2 cartons de boss = <b>27 copies et 420 de scotch</b>. Les derniers cartons s’ouvrent le lendemain : la raison de revenir à J1.</p></div>
  </div>
</div>
<div class="t" style="font-size:30px;margin:30px 0 14px">Comment un carton arrive : 6 façons</div>
<div class="grille" style="grid-template-columns:repeat(3,1fr)">${ARRIVEES.map(option).join('')}</div>
<p class="refs"><b>Chez les autres :</b> Clash Royale, 4 places, coffres de 3 à 12 h, un seul à la fois, et un coffre perdu si tout est plein ; Brawl Stars a retiré ses Brawl Boxes (2022) pour une route de récompenses visibles, puis les Starr Drops ; Google Play impose d’afficher les chances d’un objet aléatoire acheté (2019). La silhouette du bot (option D) vient d’une ancienne maquette.</p>
`);
