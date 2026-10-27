// Rend chaque glb d'arme (public/assets/armes3d) en PNG détouré (fond transparent), vue 3/4, pour les planches de la fiche #15.
// Lancer depuis la racine du dépôt : node reports/armes-catalogue/outils/rendre-armes.mjs [yaw] [pitch]
// Dépend du node_modules du dépôt principal (playwright, three) : chemin NM ci-dessous.
import { createServer } from 'node:http';
import { readFileSync, existsSync } from 'node:fs';
import { join, extname, resolve } from 'node:path';
import { createRequire } from 'node:module';

const NM = 'C:/Users/Adem/Broskis/node_modules';
const ROOT = resolve('.');
const { chromium } = createRequire(join(NM, 'x.js'))('playwright');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary', '.json': 'application/json' };
const PAGE = `<!doctype html><body style="margin:0;background:transparent"><canvas id=c width=512 height=512></canvas>
<script type="importmap">{"imports":{"three":"/nm/three/build/three.module.js","three/addons/":"/nm/three/examples/jsm/"}}</script>
<script type="module">
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
const r = new THREE.WebGLRenderer({ canvas: c, alpha: true, antialias: true, preserveDrawingBuffer: true });
r.setSize(512, 512, false); r.setClearColor(0, 0); r.outputColorSpace = THREE.SRGBColorSpace;
window.render = async (url, yaw, pitch) => {
  const sc = new THREE.Scene();
  sc.add(new THREE.HemisphereLight(0xffffff, 0x8a8a99, 2.2));
  const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(2, 3, 2.5); sc.add(d);
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
  const g = await l.loadAsync(url); const o = g.scene;
  const box = new THREE.Box3().setFromObject(o), ctr = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
  o.position.sub(ctr); const root = new THREE.Group(); root.add(o); root.rotation.y = yaw; sc.add(root);
  const R = Math.max(sz.x, sz.y, sz.z) * 0.62, cam = new THREE.OrthographicCamera(-R, R, R, -R, 0.01, 50);
  cam.position.set(0, Math.sin(pitch) * 5, Math.cos(pitch) * 5); cam.lookAt(0, 0, 0);
  r.render(sc, cam); await new Promise((k) => setTimeout(k, 150)); r.render(sc, cam);
  return true;
};
window.ready = true;
</script></body>`;
const srv = createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/') { s.setHeader('content-type', 'text/html'); return s.end(PAGE); }
  const f = u.startsWith('/nm/') ? join(NM, u.slice(4)) : join(ROOT, u);
  if (!existsSync(f)) { s.statusCode = 404; return s.end(); }
  s.setHeader('content-type', MIME[extname(f)] || 'application/octet-stream'); s.end(readFileSync(f));
}).listen(0);
const port = srv.address().port;
const ARMES = { duck: 'duck-anim-512', pan: 'frying-pan-v2-512', stapler: 'stapler-anim-512', baguette: 'baguette-512', phone: 'smartphone-512', banana: 'banana-512', chair: 'office-chair-512', gnome: 'gnome-512' };
const YAW = Number(process.argv[2] ?? -0.7), PITCH = Number(process.argv[3] ?? 0.35);
const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 512, height: 512 } });
p.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE:', m.text()); });
await p.goto(`http://localhost:${port}/`); await p.waitForFunction(() => window.ready);
for (const [k, f] of Object.entries(ARMES)) {
  await p.evaluate(([u, y, pi]) => window.render(u, y, pi), [`/public/assets/armes3d/${f}.glb`, YAW, PITCH]);
  await p.locator('#c').screenshot({ path: `reports/armes-catalogue/img/${k}.png`, omitBackground: true });
  console.log('ok', k);
}
await b.close(); srv.close();
