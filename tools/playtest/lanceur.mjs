// Lanceur de la campagne playtest : exécute les axes en séquence (max 1 navigateur à la fois,
// chaque axe en ouvre un seul). Usage : node tools/playtest/lanceur.mjs [A,B,C,D,E]
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = dirname(fileURLToPath(import.meta.url));
const tous = { A: 'axeA.mjs', B: 'axeB.mjs', C: 'axeC.mjs', D: 'axeD.mjs', E: 'axeE.mjs' };
const choix = (process.argv[2] || 'A,B,C,D,E').split(',').map((s) => s.trim().toUpperCase());
for (const a of choix) {
  if (!tous[a]) { console.log(`axe ${a} inconnu`); continue; }
  console.log(`===== AXE ${a} (${tous[a]}) =====`);
  const r = spawnSync('node', [join(dir, tous[a])], { stdio: 'inherit', cwd: join(dir, '..', '..') });
  console.log(`===== AXE ${a} : code ${r.status} =====`);
}
