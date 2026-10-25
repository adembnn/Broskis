// Liste les fichiers des packs 3D (public/assets/packs) réellement utilisés par le code, et supprime le reste.
// Usage : node tools/poids/elaguer-packs.mjs            (simulation : affiche ce qui serait supprimé)
//         node tools/poids/elaguer-packs.mjs --appliquer (supprime)
//
// Un modèle est gardé si son chemin apparaît dans src/ :
//  - en littéral ('/assets/packs/.../x.gltf') ;
//  - ou via un gabarit (`${HEXP}/buildings/blue/building_${name}_blue.gltf`) : les constantes texte du fichier
//    sont remplacées, chaque ${...} restant devient un joker, et le morceau capturé doit exister comme
//    littéral 'morceau' dans le même fichier (ex. bld('windmill')).
// Puis on garde les .bin et textures cités par les .gltf/.glb gardés (buffers[].uri, images[].uri).
// Le pack d'animations n'est pas élagué (ses fichiers sont choisis par un type, pas par un chemin).
import { readdirSync, readFileSync, statSync, unlinkSync, rmdirSync } from 'node:fs';
import { join, relative, dirname, resolve, posix } from 'node:path';

const RACINE = resolve(new URL('../..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const PUBLIC = join(RACINE, 'public');
const PACKS = join(PUBLIC, 'assets', 'packs');
const ELAGUES = ['hexagon', 'furniture', 'restaurant', 'platformer', 'pirate'];
const appliquer = process.argv.includes('--appliquer');

const lister = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => {
  const p = join(d, e.name);
  return e.isDirectory() ? lister(p) : [p];
});
const url = (abs) => '/' + relative(PUBLIC, abs).split('\\').join('/');

// 1. Références dans src/
const sources = lister(join(RACINE, 'src')).filter((f) => /\.(ts|tsx|js|mjs)$/.test(f));
const modeles = new Set(ELAGUES.flatMap((p) => lister(join(PACKS, p))).filter((f) => /\.(gltf|glb)$/.test(f)).map(url));
const gardes = new Set();
const echapper = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

for (const f of sources) {
  const txt = readFileSync(f, 'utf8');
  for (const m of txt.matchAll(/\/assets\/packs\/[^'"`\s)]+?\.(?:gltf|glb)/g)) if (!m[0].includes('${')) gardes.add(m[0]);
  const consts = new Map([...txt.matchAll(/const\s+(\w+)\s*=\s*['"]([^'"]*)['"]/g)].map((m) => [m[1], m[2]]));
  for (const m of txt.matchAll(/`([^`]*\$\{[^`]*)`/g)) {
    let gabarit = m[1].replace(/\$\{(\w+)\}/g, (tout, nom) => (consts.has(nom) ? consts.get(nom) : tout));
    // Gabarit imbriqué : `${RES}/${n}.gltf` dans une fonction fléchée → déjà couvert par la substitution.
    if (!gabarit.includes('/assets/packs/')) continue;
    const morceaux = gabarit.split(/\$\{[^}]*\}/);
    if (morceaux.length === 1) continue;
    const re = new RegExp('^' + morceaux.map(echapper).join('([\\w-]+)') + '(?:\\.(?:gltf|glb))?$');
    for (const u of modeles) {
      const c = u.match(re) ?? u.replace(/\.(gltf|glb)$/, '').match(re);
      if (!c) continue;
      if (c.slice(1).every((v) => new RegExp(`['"]${echapper(v)}['"]`).test(txt))) gardes.add(u);
    }
  }
}

// 2. Dépendances des modèles gardés
const dependances = (abs) => {
  let json;
  if (abs.endsWith('.gltf')) json = JSON.parse(readFileSync(abs, 'utf8'));
  else {
    const b = readFileSync(abs);
    const len = b.readUInt32LE(12);
    json = JSON.parse(b.subarray(20, 20 + len).toString('utf8'));
  }
  return [...(json.buffers ?? []), ...(json.images ?? [])].map((x) => x.uri).filter((u) => u && !u.startsWith('data:'));
};
const garderFichiers = new Set();
const manquants = [];
for (const u of gardes) {
  if (!modeles.has(u)) { if (ELAGUES.some((p) => u.startsWith(`/assets/packs/${p}/`))) manquants.push(u); continue; }
  garderFichiers.add(u);
  for (const d of dependances(join(PUBLIC, u))) garderFichiers.add(posix.normalize(posix.join(posix.dirname(u), decodeURIComponent(d))));
}

// 3. Suppression du reste (licences et textes gardés)
const tous = ELAGUES.flatMap((p) => lister(join(PACKS, p)));
const aSupprimer = tous.filter((f) => /\.(gltf|glb|bin|png|jpg|jpeg)$/i.test(f) && !garderFichiers.has(url(f)));
const octets = aSupprimer.reduce((s, f) => s + statSync(f).size, 0);

console.log(`Modèles référencés (${gardes.size}) :`);
for (const u of [...gardes].sort()) console.log('  ' + u);
if (manquants.length) { console.error('Référencés mais absents du disque :', manquants); process.exitCode = 1; }
console.log(`Fichiers gardés dans les packs élagués : ${garderFichiers.size}`);
console.log(`Fichiers à supprimer : ${aSupprimer.length} (${(octets / 1024 / 1024).toFixed(2)} Mo)`);
if (appliquer) {
  for (const f of aSupprimer) unlinkSync(f);
  // Dossiers vidés
  const vider = (d) => { for (const e of readdirSync(d, { withFileTypes: true })) if (e.isDirectory()) vider(join(d, e.name)); if (readdirSync(d).length === 0) rmdirSync(d); };
  for (const p of ELAGUES) vider(join(PACKS, p));
  console.log('Supprimés.');
} else console.log('Simulation : relancer avec --appliquer pour supprimer.');
