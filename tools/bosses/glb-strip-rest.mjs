// Allège les animations d'un GLB brut (Blender, non compressé) : dans CHAQUE clip, retire les pistes qui restent à la pose
// de repos de leur nœud pendant tout le clip (tools/bosses/strip-static.mjs ne les retire que si elles sont au repos dans
// TOUS les clips). Sans danger avec three.js : un os sans piste dans le clip joué revient à son état d'origine (PropertyMixer
// mélange le poids manquant avec l'état d'origine), donc rien ne reste figé dans la pose d'un autre clip.
// Les accesseurs orphelins sont ensuite retirés par `gltf-transform optimize` (tools/assets/optimise.mjs).
// Usage : node tools/bosses/glb-strip-rest.mjs <in.glb> <out.glb> [--drop clip1,clip2]
import fs from 'node:fs';

const [inp, out] = process.argv.slice(2);
const dropI = process.argv.indexOf('--drop');
const DROP = new Set(dropI > 0 ? process.argv[dropI + 1].split(',') : []);
const buf = fs.readFileSync(inp);
const jlen = buf.readUInt32LE(12);
const j = JSON.parse(buf.toString('utf8', 20, 20 + jlen));
const binStart = 20 + jlen + 8;
const binLen = buf.readUInt32LE(20 + jlen);
const bin = buf.subarray(binStart, binStart + binLen);
const N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
function read(ai) {
  const a = j.accessors[ai];
  if (a.componentType !== 5126) return null;
  const bv = j.bufferViews[a.bufferView];
  const off = (bv.byteOffset ?? 0) + (a.byteOffset ?? 0);
  const n = a.count * N[a.type];
  return new Float32Array(bin.buffer.slice(bin.byteOffset + off, bin.byteOffset + off + n * 4));
}
const rest = (node, path) => {
  const nd = j.nodes[node];
  if (path === 'rotation') return nd.rotation ?? [0, 0, 0, 1];
  if (path === 'translation') return nd.translation ?? [0, 0, 0];
  if (path === 'scale') return nd.scale ?? [1, 1, 1];
  return null;
};
let before = 0, after = 0;
j.animations = j.animations.filter((an) => !DROP.has(an.name));
for (const an of j.animations) {
  before += an.channels.length;
  const keep = [];
  for (const ch of an.channels) {
    const r = rest(ch.target.node, ch.target.path);
    const vals = r && read(an.samplers[ch.sampler].output);
    let atRest = !!vals;
    if (vals) {
      const k = r.length;
      for (let i = 0; i < vals.length && atRest; i += k) {
        let d = 0, dn = 0;
        for (let c = 0; c < k; c++) { d = Math.max(d, Math.abs(vals[i + c] - r[c])); dn = Math.max(dn, Math.abs(vals[i + c] + r[c])); }
        if (Math.min(d, ch.target.path === 'rotation' ? dn : d) > 2e-4) atRest = false;
      }
    }
    if (!atRest) keep.push(ch);
  }
  const used = [...new Set(keep.map((c) => c.sampler))];
  const remap = new Map(used.map((s, i) => [s, i]));
  an.samplers = used.map((s) => an.samplers[s]);
  an.channels = keep.map((c) => ({ ...c, sampler: remap.get(c.sampler) }));
  after += an.channels.length;
}
const pad = (n) => (4 - (n % 4)) % 4;
let js = Buffer.from(JSON.stringify(j));
js = Buffer.concat([js, Buffer.alloc(pad(js.length), 0x20)]);
const head = Buffer.alloc(12); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + js.length + 8 + binLen, 8);
const jh = Buffer.alloc(8); jh.writeUInt32LE(js.length, 0); jh.write('JSON', 4);
const bh = Buffer.alloc(8); bh.writeUInt32LE(binLen, 0); bh.write('BIN\0', 4);
fs.writeFileSync(out, Buffer.concat([head, jh, js, bh, bin]));
console.log(`clips ${j.animations.length} (retirés : ${[...DROP].join(', ') || 'aucun'}) · pistes ${before} -> ${after}`);
