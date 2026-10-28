// Fiche #17 · génère et capture les planches d'économie.
// Lancer depuis la racine du dépôt : node reports/maquettes-monnaie/outils/economie.mjs [numéros…]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';

const DOSSIER = path.join(process.cwd(), 'reports/maquettes-monnaie/economie');
const PLANCHES = [
  ['planche-1-monnaie', './planche-1-monnaie.mjs'],
  ['planche-2-fusion', './planche-2-fusion.mjs'],
  ['planche-3-cartons', './planche-3-cartons.mjs'],
  ['planche-4-etoiles', './planche-4-etoiles.mjs'],
  ['planche-5-tenues', './planche-5-tenues.mjs'],
  ['planche-6-boucle', './planche-6-boucle.mjs'],
];
const voulues = process.argv.slice(2).map(Number);

const navigateur = await chromium.launch();
const onglet = await navigateur.newPage({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1.5 });
for (const [i, [nom, mod]] of PLANCHES.entries()) {
  if (voulues.length && !voulues.includes(i + 1)) continue;
  const html = (await import(`${mod}?v=${Date.now()}`)).default;
  const f = path.join(DOSSIER, `${nom}.html`);
  fs.writeFileSync(f, html);
  await onglet.goto(pathToFileURL(f).href);
  await onglet.evaluate(() => document.fonts.ready);
  await onglet.waitForTimeout(150);
  await onglet.screenshot({ path: path.join(DOSSIER, `${nom}.png`), fullPage: true });
  console.log('ok', nom);
}
await navigateur.close();
