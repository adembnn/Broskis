// Hook « Stop » : à chaque fin de réponse de Claude.
// Si du code a changé, vérifie que le jeu se compile (npm run build) ; sinon empêche Claude
// de conclure (code 2) et lui montre l'erreur.
// Une seule relance : au 2e passage (stop_hook_active), on laisse Claude s'arrêter dans tous
// les cas, mais si ça reste cassé un systemMessage prévient l'humain.
import { execSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

let input = {};
try { input = JSON.parse(readFileSync(0, 'utf8') || '{}'); } catch {}
// Le JSON reçu par le hook contient le `cwd` réel de la session (utile dans un worktree, où
// CLAUDE_PROJECT_DIR peut pointer ailleurs) : on le préfère quand il est présent.
const dir = input.cwd || process.env.CLAUDE_PROJECT_DIR || process.cwd();
const deuxiemePassage = !!input.stop_hook_active;
const prevenirHumain = (msg) => console.log(JSON.stringify({ systemMessage: msg }));

const run = (cmd) => execSync(cmd, { cwd: dir, stdio: 'pipe', encoding: 'utf8', shell: true });
const has = (f) => existsSync(join(dir, f));

if (!has('.git')) process.exit(0);
let changes = '';
try { changes = run('git status --porcelain').trim(); } catch { process.exit(0); }
if (!changes) process.exit(0); // rien n'a changé : rien à vérifier
const codeTouche = changes.split('\n').some((l) => /(src\/|index\.html|package\.json|vite\.config|public\/)/.test(l));

let pkg = {};
try { pkg = JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8')); } catch {}
if (!pkg.scripts?.build) {
  process.stderr.write('Pas de script "build" dans package.json : impossible de vérifier que le jeu compile. Crée le projet Vite (voir LISEZMOI, étape 0).\n');
} else if (codeTouche) {
  try { run('npm run build --silent'); }
  catch (e) {
    const log = `${e.stdout || ''}\n${e.stderr || ''}`.trim().split('\n').slice(-25).join('\n');
    if (deuxiemePassage) {
      // On a déjà relancé une fois : pas de 2e blocage (boucle infinie), mais l'humain doit savoir.
      prevenirHumain(`BUILD TOUJOURS CASSÉ après une relance. Répare-le toi-même.\n${log}`);
      process.exit(0);
    }
    process.stderr.write(`Le build échoue : le jeu ne se compile plus. Corrige avant de conclure.\n${log}\n`);
    process.exit(2);
  }
}
process.exit(0);
