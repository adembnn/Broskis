import { chromium } from 'playwright';
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
const out = await page.evaluate(async () => {
  const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
  const l = new GLTFLoader();
  const g = await l.loadAsync('/assets/pipeline-3d/frying-pan-raw.glb');
  let img, mesh;
  g.scene.traverse((o) => { if (o.isMesh && !mesh) { mesh = o; img = o.material.map.image; } });
  const c = new OffscreenCanvas(img.width, img.height);
  const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const px = (u, v) => { const d = x.getImageData(Math.round(u * img.width) % img.width, Math.round(v * img.height) % img.height, 1, 1).data; return `#${[d[0],d[1],d[2]].map(v=>v.toString(16).padStart(2,'0')).join('')}`; };
  const ge = mesh.geometry, pos = ge.attributes.position, nor = ge.attributes.normal;
  const res = { texW: img.width };
  for (const uvName of ['uv', 'uv1']) {
    const uv = ge.attributes[uvName]; if (!uv) { res[uvName] = null; continue; }
    const samples = { interiorZ: [], extBack: [] };
    let done = 0;
    for (let i = 0; i < pos.count && done < 2000; i++) {
      const nz = nor.getZ(i), y = pos.getY(i);
      const u = uv.getX(i), v = uv.getY(i);
      if (nz > 0.95 && y > 0.2 && samples.interiorZ.length < 8) { samples.interiorZ.push([+u.toFixed(3), +v.toFixed(3), px(u, v)]); done++; }
      else if (nz < -0.95 && y > 0.2 && samples.extBack.length < 8) { samples.extBack.push([+u.toFixed(3), +v.toFixed(3), px(u, v)]); done++; }
    }
    res[uvName] = samples;
  }
  return res;
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
