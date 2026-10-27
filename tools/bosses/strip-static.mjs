// Retire d'un GLB exporté par Blender les pistes d'animation « inutiles » : celles d'un noeud dont la valeur reste égale
// à sa pose de repos dans TOUS les clips (l'exporteur échantillonne translation, rotation et échelle de chaque os dans
// chaque clip : 72 os × 3 pistes × 26 clips). Un os dont une piste est constante au repos dans un clip mais animée
// dans un autre est GARDÉ partout (sinon, après le clip animé, l'os resterait figé dans sa dernière pose).
// Les données binaires orphelines sont supprimées ensuite par `gltf-transform optimize` (tools/assets/optimise.mjs).
// Usage : node tools/bosses/strip-static.mjs <boss.glb> [--keep hips.translation,acc_belly.scale]
import fs from 'node:fs';

const glbPath = process.argv[2];
const keepArg = process.argv.indexOf('--keep');
const keep = new Set(keepArg > 0 ? process.argv[keepArg + 1].split(',') : []);
const buf = fs.readFileSync(glbPath);
const jlen = buf.readUInt32LE(12);
const json = JSON.parse(buf.toString('utf8', 20, 20 + jlen));
const binStart = 20 + jlen + 8;
const bin = buf.subarray(binStart, binStart + buf.readUInt32LE(20 + jlen));

function read(accIdx) {
  const a = json.accessors[accIdx];
  const bv = json.bufferViews[a.bufferView];
  const n = { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type];
  const off = (bv.byteOffset ?? 0) + (a.byteOffset ?? 0);
  return new Float32Array(bin.buffer.slice(bin.byteOffset + off, bin.byteOffset + off + a.count * n * 4));
}
const REST = {
  translation: (n) => n.translation ?? [0, 0, 0],
  rotation: (n) => n.rotation ?? [0, 0, 0, 1],
  scale: (n) => n.scale ?? [1, 1, 1],
};
const tol = 1e-4;
// (noeud, chemin) -> { total, animated }
const stat = new Map();
for (const anim of json.animations ?? []) {
  for (const ch of anim.channels) {
    const path = ch.target.path;
    if (path === 'weights') continue;
    const node = json.nodes[ch.target.node];
    const key = `${ch.target.node}.${path}`;
    const s = anim.samplers[ch.sampler];
    const v = read(s.output);
    const rest = REST[path](node);
    const w = rest.length;
    let moving = false;
    for (let i = 0; i < v.length && !moving; i += w) {
      for (let k = 0; k < w; k++) {
        // quaternion : q et -q sont la même rotation
        const d = Math.abs(v[i + k] - rest[k]);
        const dn = path === 'rotation' ? Math.abs(v[i + k] + rest[k]) : d;
        if (Math.min(d, dn) > tol) { moving = true; break; }
      }
      if (path === 'rotation' && moving) {   // seconde chance : toute la clé est -q
        let allNeg = true;
        for (let k = 0; k < 4; k++) if (Math.abs(v[i + k] + rest[k]) > tol) allNeg = false;
        if (allNeg) moving = false;
      }
    }
    const e = stat.get(key) ?? { moving: false };
    e.moving ||= moving;
    stat.set(key, e);
  }
}
let removed = 0, total = 0;
for (const anim of json.animations ?? []) {
  anim.channels = anim.channels.filter((ch) => {
    total++;
    if (ch.target.path === 'weights') return true;
    const name = json.nodes[ch.target.node].name;
    if (keep.has(`${name}.${ch.target.path}`)) return true;
    const e = stat.get(`${ch.target.node}.${ch.target.path}`);
    if (e && !e.moving) { removed++; return false; }
    return true;
  });
}
let jb = Buffer.from(JSON.stringify(json), 'utf8');
jb = Buffer.concat([jb, Buffer.alloc((4 - (jb.length % 4)) % 4, 0x20)]);
const head = Buffer.alloc(12);
head.write('glTF', 0); head.writeUInt32LE(2, 4);
head.writeUInt32LE(12 + 8 + jb.length + 8 + bin.length, 8);
const jh = Buffer.alloc(8); jh.writeUInt32LE(jb.length, 0); jh.write('JSON', 4);
const bh = Buffer.alloc(8); bh.writeUInt32LE(bin.length, 0); bh.write('BIN\0', 4);
fs.writeFileSync(glbPath, Buffer.concat([head, jh, jb, bh, bin]));
console.log(`[strip-static] ${removed} pistes retirées sur ${total} (${(100 * removed / total).toFixed(0)} %)`);
