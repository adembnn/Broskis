// Compteur de coût des images générées : parcourt tous les reports/**/usage.json.
// Prix : texte d'entrée 5 $/M, image d'entrée 10 $/M, image de sortie 30 $/M.
// Le plafond de la phase bible (30 $) se compte depuis AVANT_BIBLE, relevé le 2026-10-25.
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const REPORTS = join(process.cwd(), 'reports');
const PLAFOND_BIBLE = 30; // $
const AVANT_BIBLE = 3.162; // $, total des générations déjà faites avant la phase bible

const PAR_DOSSIER = new Map();
let texteEntree = 0, imageEntree = 0, imageSortie = 0;

function* explorer(d) {
  for (const f of readdirSync(d, { withFileTypes: true })) {
    const p = join(d, f.name);
    if (f.isDirectory()) yield* explorer(p);
    else if (f.name === 'usage.json') yield p;
  }
}

for (const f of explorer(REPORTS)) {
  const u = JSON.parse(readFileSync(f, 'utf8'));
  const entrees = Array.isArray(u) ? u : Object.values(u);
  let dossier = 0;
  for (const v of entrees) {
    if (!v || typeof v !== 'object' || !('input_tokens' in v)) continue;
    const tIn = v.input_tokens_details?.text_tokens ?? v.input_tokens ?? 0;
    const iIn = v.input_tokens_details?.image_tokens ?? 0;
    const iOut = v.output_tokens_details?.image_tokens ?? v.output_tokens ?? 0;
    dossier += tIn * 5e-6 + iIn * 10e-6 + iOut * 30e-6;
    texteEntree += tIn; imageEntree += iIn; imageSortie += iOut;
  }
  const rel = f.replace(REPORTS + '\\', '').replace(REPORTS + '/', '').replace(/[/\\]usage\.json$/, '');
  PAR_DOSSIER.set(rel, dossier);
}

let total = 0;
for (const [d, c] of [...PAR_DOSSIER.entries()].sort()) {
  console.log(`${d.padEnd(30)} ${c.toFixed(3)} $`);
  total += c;
}
const depuis = total - AVANT_BIBLE;
console.log(`\nTotal général      : ${total.toFixed(2)} $  (texte entrée ${texteEntree}, image entrée ${imageEntree}, image sortie ${imageSortie})`);
console.log(`Avant la bible     : ${AVANT_BIBLE.toFixed(2)} $`);
console.log(`Depuis la bible    : ${depuis.toFixed(2)} $`);
console.log(`Reste sur 30 $     : ${(PLAFOND_BIBLE - depuis).toFixed(2)} $`);
