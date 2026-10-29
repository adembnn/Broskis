// Audit piscine (assets 3D) : inventaire du .glb tel que le moteur le charge. Lit le JSON + les accessoires du GLB (aucun rendu).
// Usage : node tools/arenes/audit-piscine-inventaire.mjs [pool.glb] [sortie.json]
// Sortie : une ligne par NOEUD (instance) et une par MAILLAGE unique : triangles, matériaux, feuilles de texture, boîte englobante (repère jeu : x est, y haut),
// indices de défauts mesurables (sommets dédoublés d'encre, UV hors [0,1], épaisseur nulle). Indices seulement : le jugement se fait sur les images.
import fs from 'node:fs'; import path from 'node:path';
import { Matrix4, Vector3, Quaternion, Box3 } from 'three';
const [inp = 'public/assets/arenas/pool.glb', out = 'reports/arenes-v1/assets-3d/inventaire.json'] = process.argv.slice(2);
const buf = fs.readFileSync(inp); const jl = buf.readUInt32LE(12);
const j = JSON.parse(buf.slice(20, 20 + jl).toString()); const bin = buf.slice(20 + jl + 8);
const acc = (i) => {
  const a = j.accessors[i], bv = j.bufferViews[a.bufferView]; const off = (bv.byteOffset || 0) + (a.byteOffset || 0);
  const nc = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type]; const T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array, 5121: Uint8Array }[a.componentType];
  const bytes = T.BYTES_PER_ELEMENT; const stride = bv.byteStride || nc * bytes; const arr = new T(a.count * nc);
  for (let i2 = 0; i2 < a.count; i2++) for (let c = 0; c < nc; c++) arr[i2 * nc + c] = new T(bin.buffer, bin.byteOffset + off + i2 * stride + c * bytes, 1)[0];
  return { arr, nc, a };
};
const texOfMat = (mi) => { const m = j.materials[mi]; const t = m.pbrMetallicRoughness?.baseColorTexture ?? m.emissiveTexture; if (!t) return null; const tx = j.textures[t.index]; const src = tx.source ?? tx.extensions?.EXT_texture_webp?.source; return j.images[src].name; };
const meshes = j.meshes.map((m, mi) => {
  let tris = 0, ink = { v: 0, uniq: 0, tris: 0 }; const mats = new Set(), tex = new Set(); const box = new Box3(); let uvOut = 0, uvN = 0, dupAll = 0, vAll = 0;
  for (const p of m.primitives) {
    const mat = j.materials[p.material]; mats.add(mat.name); const t = texOfMat(p.material); if (t) tex.add(t);
    const idx = p.indices !== undefined ? acc(p.indices).arr : null; const pos = acc(p.attributes.POSITION); const n = idx ? idx.length : pos.a.count; tris += n / 3;
    const mn = pos.a.min, mx = pos.a.max; if (mn) { box.expandByPoint(new Vector3(...mn)); box.expandByPoint(new Vector3(...mx)); }
    const keys = new Set(); for (let i = 0; i < pos.a.count; i++) keys.add(`${pos.arr[i * 3].toFixed(4)},${pos.arr[i * 3 + 1].toFixed(4)},${pos.arr[i * 3 + 2].toFixed(4)}`);
    vAll += pos.a.count; dupAll += pos.a.count - keys.size;
    if (mat.name === 'M_ink') { ink.v += pos.a.count; ink.uniq += keys.size; ink.tris += n / 3; }
    if (p.attributes.TEXCOORD_0 !== undefined) { const uv = acc(p.attributes.TEXCOORD_0).arr; for (let i = 0; i < uv.length; i += 2) { uvN++; if (uv[i] < -0.001 || uv[i] > 1.001 || uv[i + 1] < -0.001 || uv[i + 1] > 1.001) uvOut++; } }
  }
  const sz = box.getSize(new Vector3());
  return { mesh: mi, tris: Math.round(tris), mats: [...mats], sheets: [...tex], inkTris: ink.tris, inkDupPct: ink.v ? +(100 * (1 - ink.uniq / ink.v)).toFixed(1) : null,
    dupPct: vAll ? +(100 * dupAll / vAll).toFixed(1) : 0, uvOutPct: uvN ? +(100 * uvOut / uvN).toFixed(1) : 0, localSize: sz.toArray().map((v) => +v.toFixed(3)),
    thin: Math.min(...sz.toArray().filter((v, i, a) => true)) < 0.02 };
});
// monde
const world = new Map();
const mat4 = (n) => n.matrix ? new Matrix4().fromArray(n.matrix) : new Matrix4().compose(new Vector3(...(n.translation || [0, 0, 0])), new Quaternion(...(n.rotation || [0, 0, 0, 1])), new Vector3(...(n.scale || [1, 1, 1])));
const walk = (i, parent, root) => {
  const n = j.nodes[i]; const m = parent.clone().multiply(mat4(n)); world.set(i, { m, root });
  for (const c of n.children || []) walk(c, m, root);
};
for (const r of j.scenes[j.scene].nodes) walk(r, new Matrix4(), r);
const nodes = [];
for (const r of j.scenes[j.scene].nodes) {
  const box = new Box3(); let tris = 0; const mesh = new Set(); const stack = [r];
  while (stack.length) { const i = stack.pop(); const n = j.nodes[i]; (n.children || []).forEach((c) => stack.push(c));
    if (n.mesh === undefined) continue; const me = meshes[n.mesh]; tris += me.tris; mesh.add(n.mesh);
    const lm = world.get(i).m; const p0 = j.meshes[n.mesh].primitives[0]; const a = j.accessors[p0.attributes.POSITION];
    // boîte de TOUTES les primitives
    for (const pr of j.meshes[n.mesh].primitives) { const aa = j.accessors[pr.attributes.POSITION]; for (const cx of [0, 1]) for (const cy of [0, 1]) for (const cz of [0, 1]) box.expandByPoint(new Vector3(cx ? aa.max[0] : aa.min[0], cy ? aa.max[1] : aa.min[1], cz ? aa.max[2] : aa.min[2]).applyMatrix4(lm)); }
  }
  const n = j.nodes[r]; const c = box.getCenter(new Vector3()), s = box.getSize(new Vector3());
  // pièces longues (> 5 m) : le sommet le plus proche du centre de l'arène (0, -0.5, 0), pour cadrer une section (vues de proximité)
  let near = null;
  if (Math.max(s.x, s.y, s.z) > 5) {
    const ref = new Vector3(0, -0.5, 0); let best = 1e9; const st2 = [r];
    while (st2.length) { const i = st2.pop(); const nn = j.nodes[i]; (nn.children || []).forEach((cc) => st2.push(cc)); if (nn.mesh === undefined) continue;
      for (const pr of j.meshes[nn.mesh].primitives) { if (j.materials[pr.material].name === 'M_ink') continue; const pa = acc(pr.attributes.POSITION); const v = new Vector3();
        for (let q = 0; q < pa.a.count; q += 1) { v.set(pa.arr[q * 3], pa.arr[q * 3 + 1], pa.arr[q * 3 + 2]).applyMatrix4(world.get(i).m); const d = v.distanceTo(ref); if (d < best) { best = d; near = v.toArray().map((x) => +x.toFixed(2)); } } } }
  }
  nodes.push({ node: r, name: n.name, prefix: (n.name.match(/^(static|phys|break|move)_/) || [])[1] || '?', tris, meshes: [...mesh], extras: n.extras ?? null,
    near, center: c.toArray().map((v) => +v.toFixed(2)), size: s.toArray().map((v) => +v.toFixed(2)) });
}
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify({ totalTris: nodes.reduce((a, n) => a + n.tris, 0), nNodes: nodes.length, nMeshes: meshes.length, images: j.images.map((i) => i.name), nodes, meshes }, null, 1));
console.log('noeuds', nodes.length, 'maillages', meshes.length, 'triangles (instances comptees)', nodes.reduce((a, n) => a + n.tris, 0));
