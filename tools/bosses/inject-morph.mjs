// Ajoute les pistes de morph targets (poids) d'un fichier annexe JSON dans les clips d'un GLB déjà exporté.
// Pourquoi : l'exporteur glTF de Blender 5.0 n'écrit pas les animations de shape keys d'un mesh skinné (aucune erreur,
// juste aucune piste `weights`). anim_bake.export_boss écrit donc les valeurs en JSON et appelle ce script.
// Usage : node tools/bosses/inject-morph.mjs <boss.glb> <morph.json>
//   morph.json = { clips: { <clip>: { times: [s...], meshes: { <nom d'objet mesh>: { <shape key>: [valeur par instant] } } } } }
import fs from 'node:fs';

const [glbPath, sidecarPath] = process.argv.slice(2);
const buf = fs.readFileSync(glbPath);
if (buf.toString('utf8', 0, 4) !== 'glTF') throw new Error('pas un GLB');
const jlen = buf.readUInt32LE(12);
const json = JSON.parse(buf.toString('utf8', 20, 20 + jlen));
const binLen = buf.readUInt32LE(20 + jlen);
let bin = buf.subarray(20 + jlen + 8, 20 + jlen + 8 + binLen);
const side = JSON.parse(fs.readFileSync(sidecarPath, 'utf8'));

const chunks = [bin];
let offset = bin.length;
function addBuffer(typed) {
  const data = Buffer.from(typed.buffer, typed.byteOffset, typed.byteLength);
  const pad = (4 - (offset % 4)) % 4;
  if (pad) { chunks.push(Buffer.alloc(pad)); offset += pad; }
  json.bufferViews.push({ buffer: 0, byteOffset: offset, byteLength: data.length });
  chunks.push(data);
  offset += data.length;
  return json.bufferViews.length - 1;
}
function addAccessor(view, count, type, min, max) {
  const a = { bufferView: view, componentType: 5126, count, type };
  if (min) a.min = min;
  if (max) a.max = max;
  json.accessors.push(a);
  return json.accessors.length - 1;
}

let added = 0;
for (const [clip, data] of Object.entries(side.clips)) {
  const anim = json.animations?.find((a) => a.name === clip);
  if (!anim) { console.warn('clip absent du GLB :', clip); continue; }
  for (const [meshObj, keys] of Object.entries(data.meshes)) {
    const nodeIdx = json.nodes.findIndex((n) => n.name === meshObj && n.mesh !== undefined);
    if (nodeIdx < 0) { console.warn('noeud mesh absent :', meshObj); continue; }
    const mesh = json.meshes[json.nodes[nodeIdx].mesh];
    const names = mesh.extras?.targetNames ?? [];
    const n = names.length;
    const T = data.times.length;
    const times = new Float32Array(data.times);
    const w = new Float32Array(T * n);
    for (let t = 0; t < T; t++) for (let k = 0; k < n; k++) w[t * n + k] = keys[names[k]]?.[t] ?? 0;
    const tAcc = addAccessor(addBuffer(times), T, 'SCALAR', [times[0]], [times[T - 1]]);
    const wAcc = addAccessor(addBuffer(w), T * n, 'SCALAR');
    anim.samplers.push({ input: tAcc, output: wAcc, interpolation: 'LINEAR' });
    anim.channels.push({ sampler: anim.samplers.length - 1, target: { node: nodeIdx, path: 'weights' } });
    added++;
  }
}
const newBin = Buffer.concat(chunks);
const padBin = (4 - (newBin.length % 4)) % 4;
const binOut = Buffer.concat([newBin, Buffer.alloc(padBin)]);
json.buffers[0].byteLength = binOut.length;
let jb = Buffer.from(JSON.stringify(json), 'utf8');
const jpad = (4 - (jb.length % 4)) % 4;
jb = Buffer.concat([jb, Buffer.alloc(jpad, 0x20)]);
const head = Buffer.alloc(12);
head.write('glTF', 0); head.writeUInt32LE(2, 4);
head.writeUInt32LE(12 + 8 + jb.length + 8 + binOut.length, 8);
const jh = Buffer.alloc(8); jh.writeUInt32LE(jb.length, 0); jh.write('JSON', 4);
const bh = Buffer.alloc(8); bh.writeUInt32LE(binOut.length, 0); bh.write('BIN\0', 4);
fs.writeFileSync(glbPath, Buffer.concat([head, jh, jb, bh, binOut]));
console.log(`[inject-morph] ${added} pistes weights ajoutées dans ${glbPath}`);
