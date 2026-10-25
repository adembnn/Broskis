// Prépare les images des maquettes : stickers détourés (fond magenta retiré) et rendus des persos KayKit.
// Lancer depuis C:\Users\Adem\Broskis : node reports/maquettes-accueil/outils/preparer-images.mjs
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from 'playwright';

const RACINE = process.cwd();
const SORTIE = path.join(RACINE, 'reports/maquettes-accueil/img');
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.glb': 'model/gltf-binary', '.jpg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp' };

const serveur = http.createServer((req, res) => {
  const p = path.join(RACINE, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
}).listen(5791);

const stickers = {
  baguette: 'public/assets/presets/baguette.jpg', banane: 'public/assets/presets/banana.jpg',
  poele: 'public/assets/presets/frying-pan.jpg', nain: 'public/assets/presets/garden-gnome.jpg',
  chaises: 'public/assets/presets/office-chair.jpg', canard: 'public/assets/presets/rubber-duck.jpg',
  telephone: 'public/assets/presets/smartphone.jpg', agrafeuse: 'public/assets/presets/stapler.jpg',
  mug: 'public/demo-cache/stickers/coffee-mug.jpg', livre: 'public/demo-cache/stickers/hardcover-book.jpg',
  casque: 'public/demo-cache/stickers/headphones.jpg', ourson: 'public/demo-cache/stickers/plush-toy.jpg',
  basket: 'public/demo-cache/stickers/sneaker.jpg', gourde: 'public/demo-cache/stickers/water-bottle.jpg',
  'mug-blaster': 'public/test/stickers/mug-blaster.jpg', 'poele-bouclier': 'public/test/stickers/pan-shield.jpg',
};

const page = `<!doctype html><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
window.detourer = async (url) => {
  const img = new Image(); img.src = url; await img.decode();
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0);
  const d = g.getImageData(0, 0, c.width, c.height); const p = d.data;
  let x0 = c.width, y0 = c.height, x1 = 0, y1 = 0;
  for (let i = 0; i < p.length; i += 4) {
    const r = p[i], gg = p[i+1], b = p[i+2];
    const m = Math.min(r, b) - gg; // magenta : rouge et bleu hauts, vert bas
    let a = 1 - Math.min(1, Math.max(0, (m - 40) / 110));
    if (a < 1) { const k = Math.max(0, Math.min(r, b) - gg) * (1 - a); p[i] = Math.max(0, r - k); p[i+2] = Math.max(0, b - k); }
    p[i+3] = Math.round(a * 255);
    if (a > 0.5) { const j = i / 4, x = j % c.width, y = (j / c.width) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  g.putImageData(d, 0, 0);
  const o = document.createElement('canvas'); o.width = x1 - x0 + 9; o.height = y1 - y0 + 9;
  o.getContext('2d').drawImage(c, x0 - 4, y0 - 4, o.width, o.height, 0, 0, o.width, o.height);
  return o.toDataURL('image/png');
};
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.setClearColor(0, 0);
window.rendre = async (modele, clip, t, cadrage, silhouette) => {
  const gltf = await loader.loadAsync('/public/assets/characters/' + modele + '.glb');
  const scene = new THREE.Scene(); const root = gltf.scene;
  root.traverse((o) => {
    const parent = o.parent?.name;
    if (['handslot.l','handslot.r','handslotl','handslotr'].includes(parent)) o.visible = false;
    if (o.isMesh) { const s = o.material; o.material = silhouette ? new THREE.MeshBasicMaterial({ color: 0x2B1D14 }) : new THREE.MeshToonMaterial({ map: s.map ?? null, color: s.color ?? new THREE.Color(0xffffff) }); }
  });
  scene.add(root);
  const a = gltf.animations.find((c) => c.name === clip) ?? gltf.animations[0];
  const mixer = new THREE.AnimationMixer(root); mixer.clipAction(a).play(); mixer.update(t);
  root.rotation.y = cadrage.rot ?? 0.35;
  root.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(root); const h = box.max.y - box.min.y;
  const W = cadrage.w, H = cadrage.h; renderer.setSize(W, H, false);
  const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
  const cy = box.min.y + h * cadrage.cy;
  cam.position.set(0, cy + h * 0.06, h * cadrage.dist); cam.lookAt(0, cy, 0);
  scene.add(new THREE.HemisphereLight(0xfff6e6, 0x6a5a50, 2.3));
  const key = new THREE.DirectionalLight(0xffffff, 2.6); key.position.set(-2, 3, 3); scene.add(key);
  renderer.render(scene, cam);
  return rogner(renderer.domElement);
};
function rogner(src) {
  const c = document.createElement('canvas'); c.width = src.width; c.height = src.height;
  const g = c.getContext('2d'); g.drawImage(src, 0, 0);
  const p = g.getImageData(0, 0, c.width, c.height).data;
  let x0 = c.width, y0 = c.height, x1 = 0, y1 = 0;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (p[(y * c.width + x) * 4 + 3] > 20) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const o = document.createElement('canvas'); o.width = x1 - x0 + 3; o.height = y1 - y0 + 3;
  o.getContext('2d').drawImage(c, x0 - 1, y0 - 1, o.width, o.height, 0, 0, o.width, o.height);
  return o.toDataURL('image/png');
}
window.pret = true;
</script>`;
fs.writeFileSync(path.join(SORTIE, '_rendu.html'), page);

const nav = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await nav.newPage();
p.on('console', (m) => console.log('page:', m.text()));
await p.goto('http://localhost:5791/reports/maquettes-accueil/img/_rendu.html');
await p.waitForFunction(() => window.pret);
const ecrire = (nom, data) => fs.writeFileSync(path.join(SORTIE, nom), Buffer.from(data.split(',')[1], 'base64'));

for (const [nom, src] of Object.entries(stickers)) ecrire(`s-${nom}.png`, await p.evaluate((u) => window.detourer(u), '/' + src));

const corps = { w: 700, h: 900, cy: 0.5, dist: 2.6 };
const buste = { w: 512, h: 512, cy: 0.74, dist: 1.25 };
const persos = [
  ['knight', 'idle', 0.4, corps, false, 'p-knight-corps.png'],
  ['knight', 'cheer', 0.5, corps, false, 'p-knight-cheer.png'],
  ['barbarian', 'idle', 0.4, buste, false, 'p-barbarian-buste.png'],
  ['barbarian', 'idle', 0.4, corps, false, 'p-barbarian-corps.png'],
  ['skeleton_warrior', 'taunt', 0.6, buste, false, 'p-boss-buste.png'],
  ['skeleton_warrior', 'taunt', 0.6, corps, true, 'p-boss-silhouette.png'],
  ['skeleton_warrior', 'idle', 0.4, corps, false, 'p-boss-corps.png'],
  ['rogue_hooded', 'idle', 0.4, corps, false, 'p-rogue-corps.png'],
  ['skeleton_mage', 'idle', 0.4, corps, false, 'p-skmage-corps.png'],
  ['mage', 'idle', 0.4, buste, false, 'p-mage-buste.png'],
];
for (const [m, c, t, cad, sil, nom] of persos) ecrire(nom, await p.evaluate(([m, c, t, cad, sil]) => window.rendre(m, c, t, cad, sil), [m, c, t, cad, sil]));
fs.copyFileSync(path.join(RACINE, 'public/assets/sky/cuisine.webp'), path.join(SORTIE, 'ciel-cuisine.webp'));
fs.copyFileSync(path.join(RACINE, 'public/fonts/lilita-one-latin.woff2'), path.join(SORTIE, 'lilita-one-latin.woff2'));
fs.copyFileSync(path.join(RACINE, 'public/fonts/nunito-latin.woff2'), path.join(SORTIE, 'nunito-latin.woff2'));
fs.unlinkSync(path.join(SORTIE, '_rendu.html'));
await nav.close(); serveur.close();
console.log('ok', fs.readdirSync(SORTIE).length, 'fichiers');
