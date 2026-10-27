// Planches de casting des boss (fiche #16) : 1 par chapitre. Usage : node reports/bosses/outil/casting.mjs
// RIEN DE VISUEL N'EST RETENU : maquettes de principe pour juger silhouette, échelle et lisibilité.
import { chromium } from 'file:///C:/Users/Adem/Broskis/node_modules/playwright/index.mjs';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import persos, { bro, O } from './persos.mjs';

const DIR = join(import.meta.dirname, '..');
const FONTS = `
@font-face { font-family: "Lilita One"; src: url(../maquettes-hud/assets/lilita-one-latin.woff2) format("woff2"); }
@font-face { font-family: "Nunito"; src: url(../maquettes-hud/assets/nunito-latin.woff2) format("woff2"); font-weight: 200 1000; }`;

const svg = (key, w) => `<svg viewBox="0 0 300 300" width="${w}" height="${w}" xmlns="http://www.w3.org/2000/svg" style="font-family:'Lilita One'">
  <ellipse cx="120" cy="288" rx="110" ry="7" fill="${O}" opacity=".18"/>
  ${persos[key]()}
  ${bro(268)}
  <ellipse cx="268" cy="288" rx="24" ry="4" fill="${O}" opacity=".18"/>
</svg>`;

const card = (c) => `
<div class="card">
  <div class="tete"><span class="lettre">${c.l}</span><span class="nom">${c.nom}</span></div>
  <div class="qui">${c.qui}</div>
  <div class="vue">
    <div class="grand">${svg(c.k, 270)}</div>
    <div class="tel">
      <div class="lab">Sur téléphone (taille réelle)</div>
      <div class="telrow">${svg(c.k, 176)}<div class="sil">${svg(c.k, 176)}</div></div>
      <div class="lab2">couleur · silhouette seule</div>
    </div>
  </div>
  <dl>
    <dt>Pouvoir</dt><dd>${c.pouvoir}</dd>
    <dt>Alerte</dt><dd>${c.alerte}</dd>
    <dt>Phases</dt><dd>${c.phases}</dd>
    <dt>Arme gagnée</dt><dd>${c.arme}</dd>
    ${c.note ? `<dt class="n">Attention</dt><dd class="n">${c.note}</dd>` : ''}
  </dl>
</div>`;

const page = (titre, sous, cartes) => `<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>${FONTS}
* { box-sizing: border-box; margin: 0; }
body { background: #1a120c; font-family: Nunito, sans-serif; padding: 28px; width: 1640px; color: #F0E9DC; }
h1 { font: 400 40px "Lilita One"; color: #F7C325; }
.sous { font-size: 16px; font-weight: 700; margin: 6px 0 20px; max-width: 1500px; line-height: 1.35; }
.mention { display: inline-block; background: #F7C325; color: #2B1D14; font-weight: 900; padding: 3px 10px; border-radius: 6px; margin-right: 8px; }
.grille { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.card { background: #F4EAD2; color: #2B1D14; border: 5px solid #000; border-radius: 18px; padding: 14px 16px 16px; }
.tete { display: flex; align-items: center; gap: 10px; }
.lettre { font: 400 26px "Lilita One"; background: #2B1D14; color: #F7C325; width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; }
.nom { font: 400 28px "Lilita One"; }
.qui { font-size: 14px; font-weight: 800; margin: 6px 0 8px; line-height: 1.3; min-height: 54px; }
.vue { display: flex; gap: 12px; align-items: flex-start; background: #E4D3AE; border-radius: 12px; padding: 8px; }
.tel .lab { font-size: 12px; font-weight: 900; text-transform: uppercase; letter-spacing: .04em; margin-bottom: 4px; }
.tel .lab2 { font-size: 12px; font-weight: 700; margin-top: 2px; opacity: .75; }
.telrow { display: flex; flex-direction: column; gap: 4px; }
.sil svg { filter: brightness(0); }
dl { margin-top: 10px; font-size: 14px; line-height: 1.32; }
dt { font-weight: 900; font-size: 12px; text-transform: uppercase; letter-spacing: .05em; color: #8A4B14; margin-top: 6px; }
dd { margin: 0; font-weight: 700; }
dt.n { color: #B3261E; } dd.n { color: #7A1D17; }
</style></head><body>
<h1>${titre}</h1>
<div class="sous"><span class="mention">Maquettes de principe · rien de visuel n'est retenu</span>${sous}</div>
<div class="grille">${cartes.map(card).join('')}</div>
</body></html>`;

const CH1 = [
  { l: 'A', k: 'bill', nom: 'Big Bill Tornado', qui: 'Le champion local (lore A). Patron de Millbrook Tire and Lube, ceinture ornée d\'une jante. Il vient régler le cas du jobber qui a gagné.',
    pouvoir: 'AIRPLANE SPIN : il tourne sur lui-même, aspire les objets lâchés (bots compris), puis les relâche en éventail.',
    alerte: 'Il baisse les épaules et un souffle bleu s\'enroule, 1,2 s. Parade parfaite au lâcher : un objet lui revient dessus.',
    phases: '1 Tourne, puis s\'étourdit 2 s (fenêtre). 2 (sous 60 %) lasso de corde qui t\'attire. 3 (sous 25 %) « Blowout » : il tourne si vite qu\'il arrache les cordes.',
    arme: 'Hubcap Halo : un enjoliveur lancé qui revient. « Wheels wear them to look FORMAL. »' },
  { l: 'B', k: 'maximilian', nom: 'Mr. Maximilian', qui: 'Deux gamins dans un trench-coat. Nigel jure que c\'est un seul homme de sept pieds : « no further questions ».',
    pouvoir: 'Le haut lance en cloche, le bas fonce. Deux attaques, jamais en même temps.',
    alerte: 'Le chapeau se soulève : tir en cloche (cible au sol). Le coat se plisse vers l\'avant : charge.',
    phases: '1 Empilé. 2 (sous 50 %) le manteau tombe : « He\'s DOWN... and he\'s TWO! » Deux petits boss, un rapide, un solide, qui se percutent.',
    arme: 'The Trench Coat : jeté sur un bot, il tâtonne 2 s. « Seats TWO, comfortably. »' },
  { l: 'C', k: 'gary', nom: 'Gary the Muskrat', qui: 'La mascotte des Millbrook Muskrats. Dedans : Gary, le gars des lumières (« Gary ? GARY, THE LIGHTS! »), qui réclame ses salaires à Nigel.',
    pouvoir: 'T-SHIRT CANNON : tee-shirts roulés (parables). BELLY FLOP : plongeon ventre qui secoue le ring.',
    alerte: 'Canon qui baisse + cercle rouge de visée, 1 s. Plongeon : une ombre ronde grandit au sol, 1,2 s.',
    phases: '1 Mascotte. 2 (sous 50 %) la tête saute : Gary, plus petit et plus vif, avec l\'interrupteur. 3 (sous 25 %) lumières coupées : seul un projecteur te suit.',
    arme: 'T-Shirt Cannon : tir en éventail. « Free shirts for the FOURTEEN! »' },
  { l: 'D', k: 'coach', nom: 'Coach Pruitt', qui: 'Prof de gym invaincue à la balle au prisonnier depuis 1998. Le gymnase est son terrain.',
    pouvoir: 'DODGEBALL : salves de ballons (parables, ils repartent chez elle). SIFFLET : « FREEZE » : ce qui bouge prend un ballon.',
    alerte: 'Elle gonfle ses joues, le sifflet brille, 1 s, puis l\'écran se fige en rouge.',
    phases: '1 Un ballon à la fois. 2 salves de 3. 3 deux ballons + sifflet.',
    arme: 'The Whistle : fige 1 s les bots devant toi.',
    note: '« Immobile pendant le sifflet » punit le pouce qui bouge : à tester au toucher.' },
  { l: 'E', k: 'marshal', nom: 'Fire Marshal Dale', qui: '« Capacity: ONE HUNDRED TWELVE. You have FOURTEEN. » Il vient évacuer la salle, avec toute l\'autorité d\'un bénévole.',
    pouvoir: 'LA LANCE : jet en ligne qui repousse. EXTINCTEUR : la mousse rend le sol glissant.',
    alerte: 'Le tuyau se tend et gonfle, 1 s, avant un jet. Une flaque de mousse annonce la glisse.',
    phases: '1 Jet + mousse. 2 les sprinklers : pluie, sol glissant 5 s. 3 « EVACUATE! » balayage de toute la salle.',
    arme: 'The Extinguisher : nuage de mousse qui fait glisser.' },
];

const CH2 = [
  { l: 'A', k: 'keelhaul', nom: 'Captain Keelhaul', qui: 'Le propriétaire de la salle des fêtes, en pirate depuis vingt ans (lore A).',
    pouvoir: 'LE COUP DE LA NAPPE : il tire la nappe sous le ring ; tout ce qui est debout glisse vers un bord. Un saut au bon moment l\'évite.',
    alerte: 'La nappe se tend et frémit, 1,2 s, côté choisi.',
    phases: '1 Nappe, puis charge à la rame en mousse. 2 (sous 60 %) deux matelots. 3 (sous 25 %) il charge avec la proue.',
    arme: 'The Gravy Boat : flaque glissante. « Smallest ship in the Navy. »',
    note: 'Pensé pour une salle officielle avec tables : à replacer dans un combat clandestin.' },
  { l: 'B', k: 'dave', nom: 'Derby Dave', qui: 'Pilote de démolition. Une station-wagon enfilée comme une bouée, numéro 7.',
    pouvoir: 'CHARGE LONGUE en ligne droite, puis marche arrière. On le bat en le faisant percuter un obstacle.',
    alerte: 'Phares allumés + klaxon + pneus qui fument, 1,2 s. La ligne de charge est tracée au sol.',
    phases: '1 Charges. 2 (sous 60 %) la carrosserie se détache : une portière lancée, une roue folle. 3 (sous 25 %) dos nu : plus petit, deux fois plus vite.',
    arme: 'The Horn : klaxon, onde qui repousse. « Invented to say HELLO from far away. Aggressively. »' },
  { l: 'C', k: 'dot', nom: 'Dot Diesel', qui: 'Grutière de la casse auto, masque de soudeuse. L\'aimant géant est à elle.',
    pouvoir: 'AIMANT : attire les armes métalliques : la tienne en main et celles tombées au sol. On les reprend en la touchant.',
    alerte: 'Étincelles + arc bleu qui se tend vers ton arme, 1 s.',
    phases: '1 Aimant. 2 pluie de ferraille. 3 aimant géant : tout glisse vers elle.',
    arme: 'The Magnet : ramène à toi les armes tombées.',
    note: 'Lui voler son arme en main peut frustrer : à tester.' },
  { l: 'D', k: 'deputy', nom: 'Deputy Dale Purdy', qui: 'Shérif adjoint, candidat sept fois. « This is NOT a permitted event. » La descente de police sur le combat clandestin.',
    pouvoir: 'CONTRAVENTIONS lancées (parables : « RETURN TO SENDER! »), MENOTTES qui t\'attachent à un poteau (un saut les casse), RADAR : courir trop vite te ralentit.',
    alerte: 'Le gyrophare du chapeau change de couleur : rouge = contravention, bleu = menottes, 1 s.',
    phases: '1 Seul. 2 les phares de deux voitures balaient l\'arène. 3 sirène : les attaques s\'enchaînent.',
    arme: 'The Radar Gun : ralentit la cible touchée.' },
  { l: 'E', k: 'reggie', nom: 'Reel Reggie', qui: 'Le projectionniste du ciné-parc : un petit gars derrière le projecteur, une ombre de six mètres sur l\'écran.',
    pouvoir: 'L\'OMBRE FRAPPE : son poing géant s\'abat sur l\'écran ET sur le sol. L\'ombre au sol est la zone dangereuse.',
    alerte: 'L\'ombre elle-même : le poing se lève et grandit au sol, 1,2 s, avant de retomber.',
    phases: '1 Ombre. 2 (sous 50 %) le vrai Reggie descend te frapper : fenêtre pour le toucher. 3 la bobine saute : écran blanc, deux ombres.',
    arme: 'The Projector Lamp : éblouit (bots aveuglés 1,5 s).',
    note: 'Suppose l\'arène du ciné-parc (fiche #13).' },
  { l: 'F', k: 'walt', nom: 'Walleye Walt', qui: 'Champion du concours de pêche sur glace. Tout ce qu\'il raconte est plus gros que nature, le poisson compris.',
    pouvoir: 'LA LIGNE : un hameçon lancé qui te tire vers lui (un saut coupe la ligne).',
    alerte: 'Un fil rouge se tend vers toi + une clochette, 1 s.',
    phases: '1 Ligne. 2 la perceuse : des trous dans la glace à éviter. 3 le poisson géant, « celui qui m\'a échappé », qu\'il lance comme un tir.',
    arme: 'The Fishing Rod : tire un bot vers soi.',
    note: 'Suppose le lac gelé (fiche #13).' },
];

const jobs = [
  ['planche-ch1-casting', 'Chapitre 1 · soirée officielle, gymnase de Millbrook : 5 pistes de boss',
    'Silhouettes à l\'échelle : le héros rouge (85 unités) est dessiné à côté de chaque boss. Colonne de droite : la même silhouette à la taille qu\'elle aura sur un téléphone (écran 832×384). Le K.O. du boss suppose une barre de vie ; la règle exacte est dans la fiche #32.', CH1],
  ['planche-ch2-casting', 'Chapitre 2 · combat clandestin, sans ring : 6 pistes de boss',
    'Même échelle et même lecture. Le chapitre 2 n\'a pas d\'arène choisie (fiche #13) : trois pistes en dépendent (Reggie, Walt, Dot) et deux marchent partout (Deputy, Dave).', CH2],
];

const browser = await chromium.launch();
for (const [nom, titre, sous, cartes] of jobs) {
  const f = join(DIR, `${nom}.html`); // html de travail : supprimé après rendu
  writeFileSync(f, page(titre, sous, cartes));
  const p = await browser.newPage({ viewport: { width: 1700, height: 900 }, deviceScaleFactor: 1 });
  await p.goto('file:///' + f.replace(/\\/g, '/'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  await p.screenshot({ path: join(DIR, `${nom}.png`), fullPage: true });
  await p.close();
  console.log(nom);
}
await browser.close();
