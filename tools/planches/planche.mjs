// Compose une planche PNG par direction (grille 2×2 sur fond kraft) via Playwright.
import { chromium } from 'playwright';
import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const BASE = join(ROOT, 'reports', 'planches-univers');
const conf = JSON.parse(readFileSync(join(BASE, 'prompts.json'), 'utf8'));

const directions = {};
for (const im of conf.images) (directions[im.direction] ||= []).push(im.id);

const html = (direction, ids) => `<!doctype html><html><body style="margin:0;background:#C49A6C;font-family:Georgia,serif;width:1600px;height:1100px;display:flex;flex-direction:column;padding:28px;box-sizing:border-box">
<h1 style="margin:0 0 18px;text-align:center;color:#2B1D14;font-size:44px;letter-spacing:1px">${direction}</h1>
<div style="flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:18px">
${ids.map((id) => `<figure style="margin:0;display:flex;flex-direction:column;background:#F3E3C3;border:3px solid #2B1D14;border-radius:10px;overflow:hidden">
<img src="img/${id}.png" style="width:100%;flex:1;object-fit:cover;min-height:0">
<figcaption style="text-align:center;color:#2B1D14;font-size:20px;padding:6px">${id}</figcaption></figure>`).join('')}
</div></body></html>`;

const browser = await chromium.launch();
const lettre = (d) => d.trim()[0]; // « A · … » -> A
for (const [direction, ids] of Object.entries(directions)) {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1100 } });
  const fichierHtml = join(BASE, `_planche-${lettre(direction)}.html`);
  writeFileSync(fichierHtml, html(direction, ids));
  await page.goto(pathToFileURL(fichierHtml).href, { waitUntil: 'load' });
  await page.evaluate(() => Promise.all([...document.images].map((i) => i.complete || i.decode())));
  const out = join(BASE, `planche-${lettre(direction)}.png`);
  await page.screenshot({ path: out });
  console.log(out);
  await page.close();
}
await browser.close();
