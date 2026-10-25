// Découpe la planche img/e-armes.png avec l'algorithme de tools/planches/decouper.mjs, sans le modifier :
// sa liste PLANCHES est remplacée par la seule planche e-armes, et la sortie va dans img/e-armes/
// (le script d'origine écrirait dans img/e/ et écraserait les boutons du style e).
// Lancer depuis la racine : node reports/boutons-hud/outil-decouper-e.mjs
import { readFileSync, writeFileSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
let src = readFileSync(join(DIR, '../../tools/planches/decouper.mjs'), 'utf8');
const remplacer = (re, par) => { if (!re.test(src)) throw new Error('motif absent : ' + re); src = src.replace(re, par); };
remplacer(/const BASE = .*;/, `const BASE = ${JSON.stringify(DIR)};`);
remplacer(/const PLANCHES = \[[\s\S]*?\n\];/, `const PLANCHES = [{ src: 'e-armes', noms: ['canard', 'poele', 'banane', 'batteur', 'lance', 'boule-neige', 'scotch', 'planche'] }];`);
remplacer(/const sous = .*;/, `const sous = p.src;`);
const tmp = join(DIR, '.decouper-e-armes.tmp.mjs');
writeFileSync(tmp, src);
try { await import(pathToFileURL(tmp).href); } finally { rmSync(tmp); }
