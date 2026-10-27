// Capture les planches HTML de reports/armes-catalogue en PNG (largeur 2000, hauteur = contenu).
// Lancer depuis la racine du dépôt : node reports/armes-catalogue/outils/capturer.mjs [nom-de-planche ...]
import { readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const { chromium } = createRequire('C:/Users/Adem/Broskis/node_modules/x.js')('playwright');

const DIR = resolve('reports/armes-catalogue');
const filtre = process.argv.slice(2);
const planches = readdirSync(DIR).filter((f) => /^planche-.*\.html$/.test(f) && (!filtre.length || filtre.some((x) => f.includes(x))));
const b = await chromium.launch();
for (const f of planches) {
  const p = await b.newPage({ viewport: { width: 2000, height: 1000 }, deviceScaleFactor: 1 });
  p.on('console', (m) => { if (m.type() === 'error') console.log('CONSOLE', f, m.text()); });
  p.on('pageerror', (e) => console.log('ERREUR', f, e.message));
  await p.goto(pathToFileURL(join(DIR, f)).href);
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => Promise.all([...document.images].map((i) => i.complete || new Promise((ok) => { i.onload = i.onerror = ok; }))));
  await p.waitForTimeout(300);
  const out = join(DIR, f.replace('.html', '.png'));
  await p.screenshot({ path: out, fullPage: true });
  console.log('ok', out);
  await p.close();
}
await b.close();
