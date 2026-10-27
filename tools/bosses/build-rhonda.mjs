// Chaîne complète de Rink Rat Rhonda (fiche #16) : modèle (option) -> rig + clips cuits -> optimisation meshopt -> public/assets/bosses/rhonda.glb
// Usage : node tools/bosses/build-rhonda.mjs [--model] [--quick]
//   --model : refait aussi le modèle et l'atlas (tools/bosses/rhonda_final.py --stage model, ~4 min)
import { spawnSync } from 'node:child_process';
import { mkdirSync, copyFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const a = process.argv.slice(2);
const blender = process.env.BLENDER ?? 'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe';
const tmp = join('tools', 'bosses', '_cache', 'rhonda');
mkdirSync(tmp, { recursive: true });
const run = (args) => { const r = spawnSync(blender, ['--background', '--python', ...args], { stdio: 'inherit' }); if (r.status !== 0) process.exit(r.status ?? 1); };
if (a.includes('--model')) run(['tools/bosses/rhonda_final.py', '--', '--stage', 'model']);
const raw = join(tmp, 'rhonda.glb');
run(['tools/bosses/rhonda_anim.py', '--', '--out', raw, ...(a.includes('--quick') ? ['--quick'] : [])]);
const r = spawnSync(process.execPath, ['tools/assets/optimise.mjs', raw, join(tmp, 'opt'), '--texture', '1024'], { stdio: 'inherit' });
if (r.status !== 0) process.exit(r.status ?? 1);
copyFileSync(join(tmp, 'opt', 'rhonda.glb'), 'public/assets/bosses/rhonda.glb');
console.log('=> public/assets/bosses/rhonda.glb', (statSync('public/assets/bosses/rhonda.glb').size / 1024).toFixed(0), 'Ko');
