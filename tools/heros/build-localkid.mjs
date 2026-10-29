// Reconstruit The Local Kid de bout en bout (fiche #36) : texture (Python) -> Blender (2 variantes de masque) -> glTF-Transform -> public/.
// Usage : node tools/heros/build-localkid.mjs [--only worn|up|girl]   (texture livrée : PNG 512 px sans perte, voir make_atlas.py)
// Sorties : public/assets/characters/local-kid.glb (garçon, masque porté, défaut), local-kid-up.glb (masque relevé) et local-kid-girl.glb (fille, masque porté).
import { spawnSync } from 'node:child_process';
import { mkdirSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ONLY = opt('--only', '');
const ROOT = resolve(import.meta.dirname, '..', '..');
const SRC = join(ROOT, 'assets-src', 'heros', 'local-kid');
const BUILD = join(SRC, '_build');
const BLENDER = opt('--blender', 'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe');
mkdirSync(BUILD, { recursive: true });

const run = (cmd, a, opts = {}) => {
  const r = spawnSync(cmd, a, { stdio: 'inherit', cwd: SRC, ...opts });
  if (r.status !== 0) { console.error('ÉCHEC :', cmd, a.join(' ')); process.exit(1); }
};

run('python', ['-W', 'ignore', 'make_atlas.py']);
const variants = [['boy', 'worn', 'local-kid.glb'], ['boy', 'up', 'local-kid-up.glb'], ['girl', 'worn', 'local-kid-girl.glb']].filter(([v, m]) => !ONLY || ONLY === m || ONLY === v);
for (const [who, mask, out] of variants) {
  const raw = join(BUILD, `local-kid-${who}-${mask}.glb`);
  run(BLENDER, ['-b', '--factory-startup', '--python', 'build_localkid.py', '--', '--variant', who, '--mask', mask, '--out', raw]);
  const dest = join(ROOT, 'public', 'assets', 'characters', out);
  // --prune false : garde tous les os (dont handslot) ; --flatten/--join false : garde la hiérarchie du squelette
  run('npx', ['-y', '@gltf-transform/cli@4', 'optimize', `"${raw}"`, `"${dest}"`, '--compress', 'meshopt', '--simplify', 'false', '--palette', 'false',
    '--instance', 'false', '--join-named', 'false', '--flatten', 'false', '--join', 'false', '--prune', 'false',
    '--texture-compress', 'false'], { shell: true });
  console.log(`${out}: ${(statSync(dest).size / 1024).toFixed(0)} Ko`);
}
