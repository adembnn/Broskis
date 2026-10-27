// Planche côte à côte « concept / moteur » pour Gary (fiche #16) : critère de sortie de la direction cartoon.
// Usage : node tools/bosses/gary-planche.mjs <sortie.png> "<titre>" <img1>[@x,y,w,h]::<légende> <img2>... (2 par ligne)
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';

const [out, title, ...items] = process.argv.slice(2);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1800, height: 1000 } });
await page.setContent(`<body style="margin:0;background:#1f1915;color:#f3e6cf;font:15px system-ui">
<div style="padding:14px 20px 4px;font-size:22px;font-weight:700;color:#f2c24e">${title}</div>
<div id="g" style="display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:10px 20px 20px"></div></body>`);
for (const [i, it] of items.entries()) {
  const [spec, label] = it.split('::');
  const [path, crop] = spec.split('@');
  const src = `data:image/png;base64,${readFileSync(path).toString('base64')}`;
  await page.evaluate(({ src, crop, label }) => new Promise((res) => {
    const im = new Image();
    im.onload = () => {
      const [x, y, w, h] = crop ? crop.split(',').map(Number) : [0, 0, im.naturalWidth, im.naturalHeight];
      const c = document.createElement('canvas'); c.width = w; c.height = h;
      c.getContext('2d').drawImage(im, x, y, w, h, 0, 0, w, h);
      c.style.cssText = 'width:100%;display:block;border-radius:6px';
      const d = document.createElement('div');
      d.appendChild(c);
      const l = document.createElement('div'); l.textContent = label || ''; l.style.cssText = 'padding:6px 2px 0';
      d.appendChild(l);
      document.getElementById('g').appendChild(d);
      res();
    };
    im.src = src;
  }), { src, crop, label });
  void i;
}
const h = await page.evaluate(() => document.body.scrollHeight);
await page.setViewportSize({ width: 1800, height: h });
await page.screenshot({ path: out });
await browser.close();
console.log('planche ->', out);
