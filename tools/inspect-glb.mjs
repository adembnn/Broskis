import { chromium } from 'playwright';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await browser.newPage();
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
const out = await page.evaluate(async () => {
  const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
  const { MeshoptDecoder } = await import('/node_modules/three/examples/jsm/libs/meshopt_decoder.module.js');
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder);
  const r = {};
  for (const name of ['frying-pan-raw.glb', 'frying-pan-v2-512.glb']) {
    const g = await l.loadAsync('/assets/pipeline-3d/' + name);
    const info = { nodes: [], meshes: [] };
    g.scene.traverse((o) => {
      info.nodes.push(o.name || '(anon)');
      if (o.isMesh) {
        const ge = o.geometry, m = o.material;
        info.meshes.push({
          name: o.name, attrs: Object.keys(ge.attributes),
          uv: ge.attributes.uv ? [Math.min(...ge.attributes.uv.array.filter((_,i)=>i%2===0)).toFixed(2), Math.max(...ge.attributes.uv.array.filter((_,i)=>i%2===0)).toFixed(2)] : null,
          hasColor: !!ge.attributes.color,
          mat: m.type, vc: m.vertexColors,
          map: m.map ? { flipY: m.map.flipY, channel: m.map.channel, cs: m.map.colorSpace, img: m.map.image?.width } : null,
        });
      }
    });
    r[name] = info;
  }
  return r;
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
