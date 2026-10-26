import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 700 } });
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
await page.evaluate(async () => {
  const THREE = await import('/node_modules/three/build/three.module.js');
  const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
  const { MeshoptDecoder } = await import('/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js');
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
  const r = new THREE.WebGLRenderer(); r.setSize(1200, 700);
  r.domElement.style.cssText = 'position:fixed;top:0;left:0;z-index:99999';
  document.body.appendChild(r.domElement);
  const s = new THREE.Scene(); s.background = new THREE.Color('#88ff88');
  const cam = new THREE.PerspectiveCamera(40, 1200 / 700, 0.01, 100);
  window.__r = { THREE, r, s, cam, l };
});
for (const f of ['frying-pan-v2-512.glb', 'frying-pan-raw.glb']) {
  await page.evaluate(async (f) => {
    const { THREE, r, s, cam, l } = window.__r;
    const g = await l.loadAsync('/assets/pipeline-3d/' + f);
    const mesh = g.scene.getObjectByProperty('isMesh', true);
    const geo = mesh.geometry;
    window.__uvInfo = { norm: geo.attributes.uv.normalized, type: geo.attributes.uv.array.constructor.name, uv1norm: geo.attributes.uv1?.normalized };
    const holder = new THREE.Object3D();
    holder.add(mesh.clone());
    holder.children[0].traverse((o) => { if (o.isMesh) o.material = new THREE.MeshBasicMaterial({ map: o.material.map }); });
    while (s.children.length) s.remove(s.children[0]);
    s.add(holder);
    cam.position.set(0.15, 0.35, 1.1); cam.lookAt(0, 0.2, 0);
    r.render(s, cam);
  }, f);
  console.log(f, await page.evaluate(() => JSON.stringify(window.__uvInfo)));
  await page.screenshot({ path: `reports/pipeline-3d-essai/v2/solo-${f.replace(/\D+/g,'')}.png` });
}
console.log('done');
await browser.close();
