// Où passe le poids d'un GLB (fiche #16) : image(s), animation, géométrie, par bufferView (taille compressée meshopt si présente).
// Usage : node tools/bosses/glb-weight.mjs <fichier.glb>
import fs from 'node:fs';

const buf = fs.readFileSync(process.argv[2]);
const jlen = buf.readUInt32LE(12);
const j = JSON.parse(buf.toString('utf8', 20, 20 + jlen));
const size = (bv) => { const v = j.bufferViews[bv]; const m = v.extensions?.EXT_meshopt_compression; return m ? m.byteLength : v.byteLength; };
const use = new Map();
const tag = (bv, t) => { if (bv != null && !use.has(bv)) use.set(bv, t); };
(j.images ?? []).forEach((im) => tag(im.bufferView, `image ${im.mimeType}`));
const accBV = (a) => j.accessors[a]?.bufferView;
const perClip = {};
for (const an of j.animations ?? []) {
  let s = 0;
  for (const sm of an.samplers) for (const a of [sm.input, sm.output]) { const bv = accBV(a); if (bv != null) { tag(bv, 'animation'); } }
  for (const sm of an.samplers) s += j.accessors[sm.output].count * ({ SCALAR: 1, VEC3: 3, VEC4: 4 }[j.accessors[sm.output].type] ?? 1);
  perClip[an.name] = { channels: an.channels.length, values: s };
}
for (const m of j.meshes ?? []) for (const p of m.primitives) { for (const a of Object.values(p.attributes)) tag(accBV(a), 'géométrie'); if (p.indices != null) tag(accBV(p.indices), 'géométrie'); for (const t of p.targets ?? []) for (const a of Object.values(t)) tag(accBV(a), 'morph'); }
for (const s of j.skins ?? []) tag(accBV(s.inverseBindMatrices), 'skin');
const tot = {};
j.bufferViews.forEach((_, i) => { const t = use.get(i) ?? 'autre (partagé)'; tot[t] = (tot[t] ?? 0) + size(i); });
console.log('fichier', Math.round(buf.length / 1024), 'Ko');
for (const [k, v] of Object.entries(tot).sort((a, b) => b[1] - a[1])) console.log(`  ${k.padEnd(22)} ${Math.round(v / 1024)} Ko`);
const top = Object.entries(perClip).sort((a, b) => b[1].values - a[1].values).slice(0, 12);
console.log('clips les plus lourds (valeurs brutes) :', top.map(([n, v]) => `${n} ${v.channels} pistes ${Math.round(v.values / 1000)}k`).join(' · '));
