// Hook « SessionStart » : donne à l'agent l'état git du dépôt (fichiers modifiés,
// dernier commit, branche, avance/retard sur origin si connu localement).
// Sortie au format JSON accepté par Claude Code et Devin. Toujours exit 0.
import { execSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

let input = {};
try { input = JSON.parse(readFileSync(0, 'utf8') || '{}'); } catch {}
// Le JSON reçu par le hook contient le `cwd` réel de la session (utile dans un worktree, où
// CLAUDE_PROJECT_DIR peut pointer ailleurs) : on le préfère quand il est présent.
const dir = input.cwd || process.env.CLAUDE_PROJECT_DIR || process.cwd();
const run = (cmd) => execSync(cmd, { cwd: dir, encoding: 'utf8', stdio: 'pipe' }).trim();

let git = 'pas de dépôt git';
try {
  const n = run('git status --porcelain').split('\n').filter(Boolean).length;
  const last = run('git log -1 --format=%s');
  const branche = run('git rev-parse --abbrev-ref HEAD');
  let dist = '';
  try {
    // Lecture locale uniquement (pas de fetch) : reflète le dernier état connu d'origin.
    const upstream = run('git rev-parse --abbrev-ref --symbolic-full-name @{u}');
    const [retard, avance] = run(`git rev-list --left-right --count ${upstream}...HEAD`).split(/\s+/).map(Number);
    if (retard || avance) dist = ` · ${avance} en avance, ${retard} en retard sur ${upstream}`;
  } catch {}
  git = `${n} fichier(s) modifié(s) non commités · branche ${branche}${dist} · dernier commit : « ${last} »`;
} catch {}

console.log(JSON.stringify({
  hookSpecificOutput: {
    hookEventName: 'SessionStart',
    additionalContext: `GIT : ${git}`,
  },
}));
process.exit(0);
