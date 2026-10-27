// Decompresse un GLB meshopt (KayKit optimise du jeu) en GLB brut lisible par Blender.
// Usage : node pool_decode_glb.mjs entree.glb sortie.glb   (cherche meshoptimizer dans node_modules du depot ou du depot principal)
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url);
let mod; for (const c of ['C:/Users/Adem/Broskis/node_modules', path.resolve(process.cwd(), '../../node_modules')]) { const f = path.join(c, 'meshoptimizer/meshopt_decoder.cjs'); if (fs.existsSync(f)) { mod = req(f); break; } }
if (!mod) throw new Error('meshoptimizer introuvable');
const D = mod.MeshoptDecoder || mod; await D.ready;
const [inp, out] = process.argv.slice(2);
const buf = fs.readFileSync(inp);
const jl = buf.readUInt32LE(12); const json = JSON.parse(buf.slice(20, 20 + jl).toString('utf8'));
const binStart = 20 + jl + 8; const bin = buf.slice(binStart, binStart + buf.readUInt32LE(20 + jl));
const parts = []; let off = 0;
const views = json.bufferViews.map(v => {
  const e = v.extensions && v.extensions.EXT_meshopt_compression;
  let data;
  if (e) {
    const src = bin.slice(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength);
    const tgt = new Uint8Array(e.count * e.byteStride);
    D.decodeGltfBuffer(tgt, e.count, e.byteStride, new Uint8Array(src), e.mode, e.filter || 'NONE');
    data = Buffer.from(tgt);
  } else data = bin.slice(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
  while (off % 4) { parts.push(Buffer.alloc(1)); off++; }
  const nv = { ...v, buffer: 0, byteOffset: off, byteLength: data.length };
  delete nv.extensions; if (e && e.byteStride) nv.byteStride = e.byteStride; if (!(nv.byteStride > 0) || !json.accessors.some(a => a.bufferView === json.bufferViews.indexOf(v) && false)) {}
  parts.push(data); off += data.length; return nv;
});
json.bufferViews = views; json.buffers = [{ byteLength: off }];
json.extensionsUsed = (json.extensionsUsed || []).filter(x => x !== 'EXT_meshopt_compression');
json.extensionsRequired = (json.extensionsRequired || []).filter(x => x !== 'EXT_meshopt_compression');
if (!json.extensionsUsed.length) delete json.extensionsUsed; if (!json.extensionsRequired.length) delete json.extensionsRequired;
const nb = Buffer.concat(parts); const pad = (4 - nb.length % 4) % 4; const binOut = Buffer.concat([nb, Buffer.alloc(pad)]);
let js = Buffer.from(JSON.stringify(json), 'utf8'); const jp = (4 - js.length % 4) % 4; js = Buffer.concat([js, Buffer.alloc(jp, 0x20)]);
const total = 12 + 8 + js.length + 8 + binOut.length; const head = Buffer.alloc(12); head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(total, 8);
const c1 = Buffer.alloc(8); c1.writeUInt32LE(js.length, 0); c1.write('JSON', 4); const c2 = Buffer.alloc(8); c2.writeUInt32LE(binOut.length, 0); c2.write('BIN\0', 4);
fs.writeFileSync(out, Buffer.concat([head, c1, js, c2, binOut])); console.log('ok', out, total);
