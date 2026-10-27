// Remplace la texture (image 0) d'un GLB brut par un PNG, sans repasser par Blender : sert à régler les couleurs d'un boss
// dans le MOTEUR en quelques secondes (recompose de l'atlas -> échange -> optimise.mjs -> captures).
// Usage : node tools/bosses/glb-swap-texture.mjs <entrée.glb> <atlas.png> <sortie.glb>
import { readFileSync, writeFileSync } from 'node:fs';

const [inp, png, out] = process.argv.slice(2);
const buf = readFileSync(inp);
const jsonLen = buf.readUInt32LE(12);
const json = JSON.parse(buf.subarray(20, 20 + jsonLen).toString('utf8'));
const binStart = 20 + jsonLen + 8;
const binLen = buf.readUInt32LE(20 + jsonLen);
let bin = buf.subarray(binStart, binStart + binLen);
const img = readFileSync(png);
const pad = (n) => (4 - (n % 4)) % 4;
const offset = bin.length + pad(bin.length);
bin = Buffer.concat([bin, Buffer.alloc(pad(bin.length)), img, Buffer.alloc(pad(img.length))]);
json.bufferViews.push({ buffer: 0, byteOffset: offset, byteLength: img.length });
json.images[0] = { ...json.images[0], bufferView: json.bufferViews.length - 1, mimeType: 'image/png' };
delete json.images[0].uri;
json.buffers[0].byteLength = bin.length;
let js = Buffer.from(JSON.stringify(json), 'utf8');
js = Buffer.concat([js, Buffer.alloc(pad(js.length), 0x20)]);
const head = Buffer.alloc(12);
head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(12 + 8 + js.length + 8 + bin.length, 8);
const ch = (len, type) => { const b = Buffer.alloc(8); b.writeUInt32LE(len, 0); b.writeUInt32LE(type, 4); return b; };
writeFileSync(out, Buffer.concat([head, ch(js.length, 0x4e4f534a), js, ch(bin.length, 0x004e4942), bin]));
console.log('texture remplacée :', out, (img.length / 1024).toFixed(0), 'Ko de PNG');
