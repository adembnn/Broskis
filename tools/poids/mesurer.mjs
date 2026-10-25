// Poids d'un dossier (dist/ par défaut) ventilé par extension.
// Usage : node tools/poids/mesurer.mjs [dossier] [--json]
import { readdirSync, statSync } from 'node:fs';
import { join, extname, resolve } from 'node:path';

const args = process.argv.slice(2);
const json = args.includes('--json');
const dir = resolve(args.find((a) => !a.startsWith('--')) ?? 'dist');

const parExt = new Map();
let total = 0;
let nb = 0;
function parcourir(d) {
  for (const e of readdirSync(d, { withFileTypes: true })) {
    const p = join(d, e.name);
    if (e.isDirectory()) parcourir(p);
    else {
      const t = statSync(p).size;
      const ext = extname(e.name).toLowerCase() || '(sans)';
      const cur = parExt.get(ext) ?? { octets: 0, fichiers: 0 };
      cur.octets += t;
      cur.fichiers += 1;
      parExt.set(ext, cur);
      total += t;
      nb += 1;
    }
  }
}
parcourir(dir);

const lignes = [...parExt.entries()].sort((a, b) => b[1].octets - a[1].octets);
if (json) {
  console.log(JSON.stringify({ dossier: dir, total, fichiers: nb, parExtension: Object.fromEntries(lignes) }, null, 2));
} else {
  const mo = (o) => (o / 1024 / 1024).toFixed(2).padStart(8) + ' Mo';
  console.log(`Poids de ${dir}`);
  for (const [ext, v] of lignes) console.log(`${ext.padEnd(10)} ${mo(v.octets)}  ${String(v.fichiers).padStart(5)} fichiers`);
  console.log(`${'TOTAL'.padEnd(10)} ${mo(total)}  ${String(nb).padStart(5)} fichiers`);
}
