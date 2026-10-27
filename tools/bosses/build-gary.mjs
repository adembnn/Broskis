// Chaîne complète de Gary the Muskrat (fiche #16) : modèle + atlas (gary_final.py) -> animation (gary_anim.py)
// -> optimisation meshopt (tools/assets/optimise.mjs, texture 1024) -> public/assets/bosses/gary.glb
// Usage : node tools/bosses/build-gary.mjs [--skip-model] [--scale S] [--quick]
import { spawnSync } from 'node:child_process';
import { mkdirSync, copyFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const a = process.argv.slice(2);
const opt = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const tmp = join(process.env.TEMP ?? '/tmp', 'gary_build');
mkdirSync(tmp, { recursive: true });
const env = { ...process.env, GARY_SCRATCH: tmp };
const blender = process.env.BLENDER ?? 'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe';
const run = (cmd, args) => { const r = spawnSync(cmd, args, { stdio: 'inherit', env }); if (r.status !== 0) process.exit(r.status ?? 1); };
if (!a.includes('--skip-model')) run(blender, ['--background', '--python', 'tools/bosses/gary_final.py', '--', '--stage', 'bake', '--size', '1024']);
const raw = join(tmp, 'gary.glb');
const extra = ['--blend', join(tmp, 'gary_prev', 'gary_skinned.blend'), '--out', raw];
if (opt('--scale')) extra.push('--scale', opt('--scale'));
if (a.includes('--quick')) extra.push('--quick');
run(blender, ['--background', '--python', 'tools/bosses/gary_anim.py', '--', ...extra]);
run(process.execPath, ['tools/assets/optimise.mjs', raw, join(tmp, 'opt'), '--texture', '1024']);
copyFileSync(join(tmp, 'opt', 'gary.glb'), 'public/assets/bosses/gary.glb');
console.log('=> public/assets/bosses/gary.glb', Math.round(statSync('public/assets/bosses/gary.glb').size / 1024), 'Ko');
