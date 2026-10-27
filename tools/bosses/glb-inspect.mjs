// Inspecte un GLB de boss : os (dont extras), clips (durée, pistes), morph targets, extras, poids de fichier.
// Usage : node tools/bosses/glb-inspect.mjs <fichier.glb> [--clips] [--ref pack|barbarian]
import fs from 'node:fs';

const f = process.argv[2];
const b = fs.readFileSync(f);
const len = b.readUInt32LE(12);
const j = JSON.parse(b.slice(20, 20 + len).toString());
const binStart = 20 + len + 8;
const bin = b.slice(binStart);
const acc = (i) => j.accessors[i];
function maxTime(i) { const a = acc(i); return a.max ? a.max[0] : 0; }

const joints = new Set((j.skins ?? []).flatMap((s) => s.joints));
const jn = [...joints].map((i) => j.nodes[i].name);
const extra = jn.filter((n) => /^(sec_|face_|acc_)/.test(n));
console.log(`fichier ${(b.length / 1024).toFixed(0)} Ko · ${j.nodes.length} noeuds · ${joints.size} joints (${extra.length} supplémentaires) · ${j.meshes?.length} meshes · ${j.skins?.length} skins`);
console.log('compression :', (j.extensionsUsed ?? []).join(', ') || 'aucune');
const morphMeshes = (j.meshes ?? []).filter((m) => m.primitives.some((p) => p.targets));
for (const m of morphMeshes) console.log(`morph : ${m.name} · ${m.primitives[0].targets.length} cibles · noms ${JSON.stringify(m.extras?.targetNames)}`);
const nodeExtras = j.nodes.filter((n) => n.extras && Object.keys(n.extras).length).map((n) => `${n.name}:${Object.keys(n.extras).join('/')}`);
console.log('extras de noeuds :', nodeExtras.join(' | ') || 'aucun');
const arm = j.nodes.find((n) => n.extras?.bossScale);
if (arm) console.log('bossScale =', arm.extras.bossScale);
const anims = j.animations ?? [];
console.log(`${anims.length} clips`);
const rows = [];
for (const a of anims) {
  let dur = 0; const paths = {}; const bonesWith = new Set();
  for (const c of a.channels) {
    const s = a.samplers[c.sampler];
    dur = Math.max(dur, maxTime(s.input));
    paths[c.target.path] = (paths[c.target.path] ?? 0) + 1;
    if (c.target.path === 'weights') bonesWith.add('morph');
    else bonesWith.add(j.nodes[c.target.node].name);
  }
  const ex = [...bonesWith].filter((n) => /^(sec_|face_|acc_)/.test(n)).length;
  rows.push({ clip: a.name, dur: +dur.toFixed(3), rot: paths.rotation ?? 0, trans: paths.translation ?? 0, scale: paths.scale ?? 0, morph: paths.weights ?? 0, extraBones: ex });
}
if (process.argv.includes('--clips')) console.table(rows);
else console.log(rows.map((r) => `${r.clip}(${r.dur}s)`).join(' '));
