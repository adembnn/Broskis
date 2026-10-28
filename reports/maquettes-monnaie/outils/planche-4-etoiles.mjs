// Planche 4 · les étoiles d'un combat : ce qui donne 1, 2 ou 3 étoiles.
import { page, etoile } from './economie-commun.mjs';

const OPTIONS = [
  { l: 'A', nom: 'Le show propre', reco: true,
    lignes: ['Win the fight', 'Never stay down', 'One showstopper'],
    sous: ['', 'aucun « relevé » utilisé', 'parade parfaite, ou K.O. au BRO SMASH'],
    obtenu: [1, 1, 0],
    pour: 'Les mêmes 3 lignes pour les 10 combats : rien à relire. La 3ᵉ étoile apprend les gestes profonds (parade, BRO SMASH) que le tutoriel ne force pas.',
    contre: 'Un joueur qui ne pare jamais plafonne à 2 étoiles. C’est voulu, mais à vérifier en test.' },
  { l: 'B', nom: 'La vie qui reste',
    lignes: ['Win the fight', 'Finish above half health', 'Finish above 80% health'],
    obtenu: [1, 1, 0],
    pour: 'Le plus simple à comprendre et à mesurer (Angry Birds, Royal Match).',
    contre: 'Récompense la prudence : rester derrière son bouclier paie plus que le spectacle. Va contre le ton de Nigel.' },
  { l: 'C', nom: 'Les objectifs de l’affiche',
    lignes: ['Win the fight', 'K.O. the Heavy first', 'Make 2 bots hit each other'],
    obtenu: [1, 0, 1],
    pour: 'Chaque combat a sa petite énigme, imprimée sur l’affiche de Nigel. Varié, rejouable.',
    contre: '30 objectifs à écrire, régler et tester ; certains se ratent sans comprendre pourquoi.' },
  { l: 'D', nom: 'L’applaudimètre',
    lignes: ['Win the fight', '3 pops from the crowd', '6 pops from the crowd'],
    sous: ['', 'chaque beau geste remplit la jauge', ''],
    obtenu: [1, 1, 1],
    pour: 'Paie le style, avec les 14 spectateurs comme jauge. Très « catch ».',
    contre: 'Une jauge de plus pendant le combat. Doublon si la monnaie est POPS (planche 1, D).' },
  { l: 'E', nom: 'Le chrono',
    lignes: ['Win the fight', 'Win in under 2:00', 'Win in under 1:15'],
    obtenu: [1, 1, 0],
    pour: 'Mesurable, clair, rejouable pour battre son temps.',
    contre: 'Pousse à foncer, et contredit la parade qui demande d’attendre. Le temps n’est pas visible en combat (HUD A3).' },
  { l: 'F', nom: 'Le contrat de Nigel',
    lignes: ['Win the fight', 'Win as booked', 'Win against the script'],
    sous: ['', 'sans « relevé »', 'avec le handicap que Nigel propose avant (ex. « no pan tonight »)'],
    obtenu: [1, 1, 0],
    pour: 'Le joueur choisit sa difficulté ; le thème « booked to lose » devient une règle.',
    contre: 'Un choix avant chaque combat, donc un écran de plus. Les handicaps sont à concevoir un par un.' },
];

const affiche = (o) => `<div style="background:#FFF6DA;border:3px solid var(--encre);border-radius:4px;padding:8px 12px 10px;transform:rotate(-1.2deg);box-shadow:0 4px 0 rgba(43,29,20,.35);position:relative">
  <div class="tape" style="left:42%;top:-12px;width:62px;height:20px"></div>
  <div class="en" style="font-size:15px;color:var(--p1f);letter-spacing:.5px">TONIGHT’S CARD</div>
  ${o.lignes.map((t, i) => `<div style="display:flex;gap:8px;align-items:flex-start;margin-top:5px">${etoile(26)}<div><div class="en" style="font-size:19px;line-height:1.1">${t}</div>${o.sous && o.sous[i] ? `<div style="font-size:13px;line-height:1.2">${o.sous[i]}</div>` : ''}</div></div>`).join('')}
</div>`;

const option = (o) => `<div class="carte${o.reco ? ' reco' : ''}">${o.reco ? '<div class="reco-tag">ma reco</div>' : ''}
  <div style="margin-bottom:10px"><span class="lettre">${o.l}</span><span class="nom" style="font-size:25px">${o.nom}</span></div>
  ${affiche(o)}
  <div style="display:flex;align-items:center;gap:8px;margin-top:12px"><span style="font-size:13.5px">fin du combat :</span>${o.obtenu.map((x) => etoile(30, !!x)).join('')}</div>
  <span class="lbl">POUR</span><p class="p">${o.pour}</p><span class="lbl">CONTRE</span><p class="p">${o.contre}</p></div>`;

export default page('BROSKIS · #17 · Étoiles', `
<h1>4 · Les étoiles d’un combat : ce qui donne 1, 2 ou 3</h1>
<p class="sous">Les 3 lignes s’affichent sur l’affiche de Nigel avant le combat (en anglais, comme en jeu), puis se cochent à la fin. Gagner donne toujours la 1ʳᵉ. Une défaite ne donne aucune étoile, mais elle paie quand même un peu (planche 6). Un combat gagné se rejoue pour aller chercher les étoiles manquantes.</p>
<div class="principe">Maquette de principe : rien de visuel n’est retenu</div>
<div class="grille" style="grid-template-columns:repeat(3,1fr)">${OPTIONS.map(option).join('')}</div>
<div class="carte" style="margin-top:28px;display:grid;grid-template-columns:1fr 1fr;gap:26px">
  <div><div class="t" style="font-size:24px">À quoi servent les étoiles (ma reco)</div>
    <p class="p">• <b>30 étoiles au plus</b> sur les 10 combats.</p>
    <p class="p">• Elles impriment des tenues : un palier de merch à 8, 16 et 24 étoiles (planche 5).</p>
    <p class="p">• Chaque étoile ajoute 10 de scotch au gain du combat (20 contre un boss).</p>
    <p class="p">• Elles ne bloquent jamais la route : on peut aller au boss avec 4 étoiles.</p></div>
  <div><div class="t" style="font-size:24px">Ce que ça demande au moteur</div>
    <p class="p">• A : compter les « relevés » (fiche #32) et deux événements déjà prévus, parade parfaite et K.O. au BRO SMASH.</p>
    <p class="p">• Les étoiles s’enregistrent par combat dans la sauvegarde locale ; on garde le meilleur résultat.</p>
    <p class="p">• Le joueur rejoue un combat gagné en touchant son nœud sur la route.</p></div>
</div>
<p class="refs"><b>Chez les autres :</b> Angry Birds et Royal Match, des étoiles au score ou aux coups restants ; Clash of Clans (solo), 3 étoiles = 50 %, hôtel de ville, 100 % ; Shadow Fight 2, des défis de combat (gagner sans arme, etc.) ; Brawl Stars, aucune étoile, des trophées. Les étoiles qui débloquent sans bloquer reprennent la règle R8 : aucun pic de difficulté imposé.</p>
`);
