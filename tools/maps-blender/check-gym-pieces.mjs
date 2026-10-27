// Contrôle du glb d'une arène : chaque pièce phys_/break_/move_ doit être DANS la salle et d'une taille jouable.
// Lit le glb comme le moteur (engine.ts addTaggedPropColliders) : la boîte d'une pièce = union de ses maillages,
// les nœuds tagués dont un ancêtre est déjà tagué ne comptent pas (un seul corps par groupe).
// Usage : node tools/maps-blender/check-gym-pieces.mjs [public/assets/arenas/gym.glb]
// Sortie : 0 si tout passe, 1 sinon (liste des fautes). Aucun navigateur.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const MAX_X = 18;          // |x| < 18 : murs à ±18
const MAX_Z = 15;          // |z| < 15
const MAX_HALF = 1.5;      // demi-taille max (m) sur chaque axe
// Exceptions déclarées : pièce -> raison. Vide tant qu'aucune pièce n'a de raison d'être plus grande.
const EXCEPTIONS = {};

const file = resolve(process.argv[2] ?? 'public/assets/arenas/gym.glb');
const buf = readFileSync(file);
const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
const loader = new GLTFLoader();
await MeshoptDecoder.ready;
loader.setMeshoptDecoder(MeshoptDecoder);
const gltf = await new Promise((ok, ko) => loader.parse(ab, '', ok, ko));
const arena = gltf.scene;
arena.updateMatrixWorld(true);

const tagged = /^(phys|break|move)_/;
const rows = [];
arena.traverse((o) => {
  if (!tagged.test(o.name)) return;
  for (let p = o.parent; p && p !== arena; p = p.parent) if (tagged.test(p.name)) return;
  const box = new THREE.Box3().setFromObject(o, true);
  if (box.isEmpty()) return;
  const c = box.getCenter(new THREE.Vector3());
  const h = box.getSize(new THREE.Vector3()).multiplyScalar(0.5);
  rows.push({ name: o.name, c, h });
});

const faults = [];
for (const r of rows) {
  const why = [];
  if (Math.abs(r.c.x) >= MAX_X) why.push(`centre x=${r.c.x.toFixed(2)} hors de |x|<${MAX_X}`);
  if (Math.abs(r.c.z) >= MAX_Z) why.push(`centre z=${r.c.z.toFixed(2)} hors de |z|<${MAX_Z}`);
  if (Math.max(r.h.x, r.h.y, r.h.z) > MAX_HALF) why.push(`demi-taille ${r.h.x.toFixed(2)}x${r.h.y.toFixed(2)}x${r.h.z.toFixed(2)} > ${MAX_HALF}`);
  if (why.length && !EXCEPTIONS[r.name]) faults.push(`${r.name}: ${why.join(' ; ')}`);
}
console.log(`${rows.length} pieces taguees lues dans ${file}`);
let maxHalf = 0, maxX = 0, maxZ = 0;
for (const r of rows) { maxHalf = Math.max(maxHalf, r.h.x, r.h.y, r.h.z); maxX = Math.max(maxX, Math.abs(r.c.x)); maxZ = Math.max(maxZ, Math.abs(r.c.z)); }
console.log(`max |x| centre = ${maxX.toFixed(2)} (limite ${MAX_X}) · max |z| centre = ${maxZ.toFixed(2)} (limite ${MAX_Z}) · max demi-taille = ${maxHalf.toFixed(2)} (limite ${MAX_HALF})`);
if (process.argv.includes('--liste')) for (const r of rows) console.log(`  ${r.name.padEnd(30)} c=(${r.c.x.toFixed(2)}, ${r.c.y.toFixed(2)}, ${r.c.z.toFixed(2)}) demi=(${r.h.x.toFixed(2)}, ${r.h.y.toFixed(2)}, ${r.h.z.toFixed(2)})`);
if (faults.length) { console.log('ECHEC :\n  ' + faults.join('\n  ')); process.exit(1); }
console.log('OK : aucune faute');
