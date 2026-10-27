// Affiche la rotation d'un os (repos + première image) dans un clip d'un GLB non compressé.
// Usage : node tools/bosses/glb-track.mjs <glb> <clip> <os> [image]
import fs from 'node:fs';
const [f, clip, bone, fr = '0'] = process.argv.slice(2);
const b = fs.readFileSync(f);
const jl = b.readUInt32LE(12);
const j = JSON.parse(b.slice(20, 20 + jl).toString());
const bin = b.slice(20 + jl + 8);
const rd = (i) => { const a = j.accessors[i], v = j.bufferViews[a.bufferView]; const n = { SCALAR: 1, VEC3: 3, VEC4: 4 }[a.type]; const o = (v.byteOffset ?? 0) + (a.byteOffset ?? 0); return new Float32Array(bin.buffer.slice(bin.byteOffset + o, bin.byteOffset + o + a.count * n * 4)); };
const node = j.nodes.findIndex((n) => n.name === bone);
console.log('repos', j.nodes[node].rotation);
const anim = j.animations.find((a) => a.name === clip);
for (const c of anim.channels) if (c.target.node === node) { const s = anim.samplers[c.sampler]; const o = rd(s.output); const w = c.target.path === 'rotation' ? 4 : 3; console.log(c.target.path, 'image', fr, Array.from(o.slice(+fr * w, +fr * w + w)).map((x) => +x.toFixed(3))); }
