// Chaîne complète de la démo : Blender (modèle + rig + clips cuits) -> optimisation meshopt -> public/assets/bosses/gary_rig.glb
// Usage : node tools/bosses/build-rig-demo.mjs [--scale 2.2] [--quick] [--name gary_rig]
import { spawnSync } from 'node:child_process';
import { mkdirSync, copyFileSync } from 'node:fs';
import { join } from 'node:path';

const a = process.argv.slice(2);
const opt = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const name = opt('--name', 'gary_rig');
const tmp = join(process.env.TEMP ?? '/tmp', 'boss_rig_build');
mkdirSync(tmp, { recursive: true });
const raw = join(tmp, `${name}.glb`);
const blender = process.env.BLENDER ?? 'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe';
const extra = ['--out', raw];
if (opt('--scale')) extra.push('--scale', opt('--scale'));
if (a.includes('--quick')) extra.push('--quick');
let r = spawnSync(blender, ['--background', '--python', 'tools/bosses/rig_demo_gary.py', '--', ...extra], { stdio: 'inherit' });
if (r.status !== 0) process.exit(r.status ?? 1);
r = spawnSync(process.execPath, ['tools/assets/optimise.mjs', raw, join(tmp, 'opt')], { stdio: 'inherit' });
if (r.status !== 0) process.exit(r.status ?? 1);
copyFileSync(join(tmp, 'opt', `${name}.glb`), `public/assets/bosses/${name}.glb`);
console.log('=> public/assets/bosses/' + name + '.glb');
