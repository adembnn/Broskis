// Monte les 3 planches d'univers (A, B, C) : 4 images en grille 2x2 sur fond kraft,
// titre de direction + légende par id. Capture 1600x1100 par direction.
import { chromium } from 'playwright';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const BASE = join(ROOT, 'reports', 'planches-univers');
const conf = JSON.parse(readFileSync(join(BASE, 'prompts.json'), 'utf8'));

const directions = [...new Set(conf.images.map((i) => i.direction))];
const browser = await chromium.launch();
for (const dir of directions) {
  const lettre = dir[0];
  const imgs = conf.images.filter((i) => i.direction === dir);
  const cellules = imgs.map((i) => `
    <figure>
      <img src="data:image/png;base64,${readFileSync(join(BASE, 'img', `${i.id}.png`)).toString('base64')}">
      <figcaption>${i.id}</figcaption>
    </figure>`).join('');
  const html = `<!doctype html><meta charset="utf-8"><style>
    body { margin:0; background:#C49A6C; font-family:'Trebuchet MS',sans-serif; padding:36px 44px; }
    h1 { color:#2B1D14; font-size:52px; margin:0 0 20px; letter-spacing:1px; }
    h1 small { font-size:26px; color:#F3E3C3; background:#2B1D14; padding:4px 14px; border-radius:8px; margin-left:16px; }
    .grid { display:grid; grid-template-columns:1fr 1fr; gap:22px; }
    figure { margin:0; }
    img { width:100%; display:block; border:5px solid #2B1D14; border-radius:10px; }
    figcaption { color:#2B1D14; font-size:20px; font-weight:bold; padding:6px 2px; }
  </style>
  <h1>BROSKIS · Direction ${dir}<small>planche ${lettre}</small></h1>
  <div class="grid">${cellules}</div>`;
  const page = await browser.newPage({ viewport: { width: 1600, height: 1100 } });
  await page.setContent(html, { waitUntil: 'load' });
  await page.screenshot({ path: join(BASE, `planche-${lettre}.png`) });
  console.log(`planche-${lettre}.png`);
  await page.close();
}
await browser.close();
