import { chromium } from 'playwright';
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
const out = await page.evaluate(async () => {
  const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
  const g = await new GLTFLoader().loadAsync('/assets/pipeline-3d/frying-pan-raw.glb');
  let mesh; g.scene.traverse((o) => { if (o.isMesh && !mesh) mesh = o; });
  const img = mesh.material.map.image;
  const c = new OffscreenCanvas(img.width, img.height); const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const px = (u, v) => { const d = x.getImageData(Math.round(u * (img.width - 1)), Math.round(v * (img.height - 1)), 1, 1).data; return (d[0] + d[1] + d[2]) / 3; };
  const ge = mesh.geometry, pos = ge.attributes.position, nor = ge.attributes.normal, uv = ge.attributes.uv;
  const buckets = { intPosZ: {}, extNegZ: {}, rimSide: {} };
  const add = (b, lum) => { const k = lum < 15 ? 'black(<15)' : lum < 60 ? 'dark(15-60)' : lum < 140 ? 'mid(60-140)' : 'light(>140)'; b[k] = (b[k] || 0) + 1; };
  for (let i = 0; i < pos.count; i++) {
    const nz = nor.getZ(i), l = px(uv.getX(i), uv.getY(i));
    if (nz > 0.8 && pos.getY(i) > 0.1) add(buckets.intPosZ, l);
    else if (nz < -0.8 && pos.getY(i) > 0.1) add(buckets.extNegZ, l);
    else if (Math.abs(nz) < 0.3 && Math.hypot(pos.getX(i), pos.getZ(i)) > 0.3) add(buckets.rimSide, l);
  }
  return buckets;
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
