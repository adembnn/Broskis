// Vérifie que .claude/hooks/garde-fou.mjs bloque ou laisse passer les bons payloads.
// Chaque cas est envoyé sur stdin du hook comme le ferait Claude Code ou Devin.
// Exit 1 au premier écart, une ligne OK/ÉCHEC par cas.
import { spawnSync } from 'node:child_process';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const hook = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '.claude', 'hooks', 'garde-fou.mjs');

const cas = [
  ['Bash, push forcé', { tool_name: 'Bash', tool_input: { command: 'git push --force origin x' } }, 2],
  ['exec, push forcé', { tool_name: 'exec', tool_input: { command: 'git push --force origin x' } }, 2],
  ['exec, Get-Content .env', { tool_name: 'exec', tool_input: { command: 'Get-Content .env' } }, 2],
  ['exec, npm run build', { tool_name: 'exec', tool_input: { command: 'npm run build' } }, 0],
  ['read, .env absolu Windows', { tool_name: 'read', tool_input: { file_path: 'C:\\x\\Broskis\\.env' } }, 2],
  ['Read, .env.local unix', { tool_name: 'Read', tool_input: { file_path: '/x/.env.local' } }, 2],
  ['read, .env.example', { tool_name: 'read', tool_input: { file_path: '.env.example' } }, 0],
  ['grep, path .env', { tool_name: 'grep', tool_input: { path: '.env' } }, 2],
  ['read, src/main.ts', { tool_name: 'read', tool_input: { file_path: 'src/main.ts' } }, 0],
  ['notebook_read, vide', { tool_name: 'notebook_read', tool_input: {} }, 0],
];

for (const [nom, payload, attendu] of cas) {
  const r = spawnSync('node', [hook], { input: JSON.stringify(payload), encoding: 'utf8' });
  const code = r.status ?? (r.error ? -1 : 0);
  const ok = code === attendu;
  console.log(`${ok ? 'OK' : 'ÉCHEC'} ${nom} (sortie ${code}, attendu ${attendu})${ok ? '' : ' · ' + (r.stderr || r.error || '').toString().slice(0, 200)}`);
  if (!ok) process.exit(1);
}
console.log('Tous les cas passent.');
