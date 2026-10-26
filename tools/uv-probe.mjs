import { chromium } from 'playwright';
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto('http://localhost:5201', { waitUntil: 'load', timeout: 20000 });
const out = await page.evaluate(async () => {
  const { GLTFLoader } = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
  const l = new GLTFLoader();
  const g = await l.loadAsync('/assets/pipeline-3d/frying-pan-raw.glb');
  const res = {};
  g.scene.traverse((o) => {
    if (!o.isMesh) return;
    const ge = o.geometry, pos = ge.attributes.position, nor = ge.attributes.normal;
    for (const uvName of ['uv', 'uv1']) {
      const uv = ge.attributes[uvName]; if (!uv) continue;
      const hits = { interiorZ: [], extBack: [], handleLow: [] };
      for (let i = 0; i < pos.count; i++) {
        const nz = nor.getZ(i), y = pos.getY(i), x = pos.getX(i);
        const u = uv.getX(i), v = uv.getY(i);
        if (nz > 0.95 && y > 0.2) hits.interiorZ.push([+u.toFixed(3), +v.toFixed(3)]);        // intérieur du bol (+Z)
        else if (nz < -0.95 && y > 0.2) hits.extBack.push([+u.toFixed(3), +v.toFixed(3)]);    // dos du bol (-Z)
        else if (y < -0.3) hits.handleLow.push([+u.toFixed(3), +v.toFixed(3)]);               // manche (-Y)
      }
      res[uvName] = { interiorZ: hits.interiorZ.slice(0, 6), extBack: hits.extBack.slice(0, 6), handleLow: hits.handleLow.slice(0, 6), nInterior: hits.interiorZ.length, nBack: hits.extBack.length };
    }
  });
  // Échantillonne les texels de la texture pour quelques UV de l'intérieur
  const m = g.scene.children[0].children?.[0] || g.scene.children[0];
  return res;
});
console.log(JSON.stringify(out, null, 1));
await browser.close();
