// Essai de couleurs de Rhonda DANS LE MOTEUR en ~1 min : recompose l'atlas (grade donné), l'échange dans le GLB brut,
// optimise, puis captures moteur (téléphone paysage) avec rhonda-check.mjs.
// Usage : node tools/bosses/rhonda-color-try.mjs <tag> --enc 0.55 --boost 1.0 --hue 12 --sat 1.2 [--lift 0.03] [--clips idle,run]
import { spawnSync } from 'node:child_process';
import { copyFileSync } from 'node:fs';

const a = process.argv.slice(2);
const tag = a[0];
const opt = (k, d) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : d; };
const blender = process.env.BLENDER ?? 'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe';
const g = ['--enc', '--boost', '--hue', '--sat', '--lift', '--shade', '--hi'].flatMap((k) => (opt(k) ? [k, opt(k)] : []));
const sh = (cmd, args) => { const r = spawnSync(cmd, args, { stdio: 'inherit' }); if (r.status !== 0) process.exit(r.status ?? 1); };
sh(blender, ['--background', '--python', 'tools/bosses/rhonda_final.py', '--', '--stage', 'regrade', '--variant', ...g]);
const C = 'tools/bosses/_cache/rhonda';
sh(process.execPath, ['tools/bosses/glb-swap-texture-rhonda.mjs', `${C}/rhonda.glb`, `${C}/rhonda_albedo.png`, `${C}/try/rhonda_try.glb`]);
sh(process.execPath, ['tools/assets/optimise.mjs', `${C}/try/rhonda_try.glb`, `${C}/try/opt`, '--texture', '1024']);
copyFileSync(`${C}/try/opt/rhonda_try.glb`, 'public/assets/bosses/rhonda_try.glb');
sh(process.execPath, ['tools/bosses/rhonda-check.mjs', 'rhonda', '--glb', '/assets/bosses/rhonda_try.glb', '--port', '5342', '--tag', 'try-' + tag,
  '--clips', opt('--clips', 'idle'), '--frames', '2', '--face-on', 'idle', '--no-morph', ...(a.includes('--no-team-tint') ? ['--no-team-tint'] : [])]);
