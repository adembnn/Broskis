import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
// Average colour of the bowl-interior pixels in pan-v2-close-34.png (dark disc region, centre-left).
const browser = await chromium.launch();
const page = await browser.newPage();
const b64 = readFileSync('reports/pipeline-3d-essai/v2/pan-v2-close-34.png').toString('base64');
const m = await page.evaluate(async (b) => {
  const img = new Image(); img.src = 'data:image/png;base64,' + b; await img.decode();
  const c = new OffscreenCanvas(img.width, img.height); const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  // Bowl region measured by eye in the P1 view (left half): dark disc centred ~ (300,330), r ~110.
  const d = x.getImageData(180, 220, 240, 220).data; const s = [0,0,0]; let n = 0;
  for (let i = 0; i < d.length; i += 4) { const r=d[i],g=d[i+1],bl=d[i+2];
    if (r < 140 && g < 120 && bl < 120) { s[0]+=r; s[1]+=g; s[2]+=bl; n++; } }
  return { n, avg: s.map((v) => Math.round(v / Math.max(1, n))), hex: '#' + s.map((v) => Math.round(v / Math.max(1, n)).toString(16).padStart(2, '0')).join('') };
}, b64);
console.log(JSON.stringify(m));
await browser.close();
