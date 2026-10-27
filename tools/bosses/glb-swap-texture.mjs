// Remplace l'image n°0 d'un GLB NON compressé (sortie brute de Blender) par un PNG : sert à régler les couleurs de l'atlas
// dans le moteur sans recuire les animations (10 min). Usage : node tools/bosses/glb-swap-texture.mjs <in.glb> <atlas.png> <out.glb>
import fs from 'node:fs';

const [inp, png, out] = process.argv.slice(2);
const buf = fs.readFileSync(inp);
const jlen = buf.readUInt32LE(12);
const json = JSON.parse(buf.toString('utf8', 20, 20 + jlen));
const binStart = 20 + jlen + 8;
const bin = buf.subarray(binStart, binStart + buf.readUInt32LE(20 + jlen));
const img = json.images[0];
const bv = json.bufferViews[img.bufferView];
const nimg = fs.readFileSync(png);
const pad = (n) => (4 - (n % 4)) % 4;
// on reconstruit le binaire : chaque bufferView recopiée, celle de l'image remplacée
const parts = [];
let off = 0;
json.bufferViews.forEach((v, i) => {
  const data = i === img.bufferView ? nimg : bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength);
  const p = pad(off);
  if (p) { parts.push(Buffer.alloc(p)); off += p; }
  v.byteOffset = off;
  v.byteLength = data.length;
  parts.push(data);
  off += data.length;
});
const p2 = pad(off);
if (p2) { parts.push(Buffer.alloc(p2)); off += p2; }
json.buffers[0].byteLength = off;
img.mimeType = 'image/png';
let js = Buffer.from(JSON.stringify(json));
js = Buffer.concat([js, Buffer.alloc(pad(js.length), 0x20)]);
const head = Buffer.alloc(12);
head.write('glTF', 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + js.length + 8 + off, 8);
const jh = Buffer.alloc(8); jh.writeUInt32LE(js.length, 0); jh.write('JSON', 4);
const bh = Buffer.alloc(8); bh.writeUInt32LE(off, 0); bh.write('BIN\0', 4);
fs.writeFileSync(out, Buffer.concat([head, jh, js, bh, ...parts]));
console.log('texture remplacée :', png, '->', out, `(${Math.round(fs.statSync(out).size / 1024)} Ko)`);
void bv;
