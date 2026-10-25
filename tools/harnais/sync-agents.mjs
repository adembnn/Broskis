// Génère .devin/agents/<nom>.md depuis chaque .claude/agents/<nom>.md (source de vérité).
// Devin ne lit pas .claude/agents : ce script traduit le frontmatter Claude
// (tools, model, ...) vers le format Devin (allowed-tools, opus/sonnet/swe).
// Usage : node tools/harnais/sync-agents.mjs [--check]
//   --check : n'écrit rien, exit 1 si un fichier manque, diffère ou est orphelin.
import { readdirSync, readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const racine = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const SRC = join(racine, '.claude', 'agents');
const DST = join(racine, '.devin', 'agents');
const MARQUEUR = '<!-- Généré par tools/harnais/sync-agents.mjs depuis .claude/agents, ne pas éditer. -->';
const check = process.argv.includes('--check');

// Correspondance outils Claude -> outils Devin.
const MAP = {
  Read: ['read'],
  Grep: ['grep'],
  Glob: ['glob'],
  Bash: ['exec', 'get_output'],
  PowerShell: ['exec', 'get_output'],
  Write: ['write'],
  Edit: ['edit'],
  NotebookEdit: ['notebook_edit'],
  WebFetch: ['webfetch'],
  WebSearch: ['web_search'],
};
const DEFAUT = ['read', 'grep', 'glob', 'exec', 'get_output', 'write', 'edit', 'webfetch', 'web_search', 'todo_write', 'skill'];
// Sous Devin, tous les agents tournent sur le modèle bon marché (décision d'Adem, 2026-10-25).
const MODELES = { opus: 'swe', sonnet: 'swe', haiku: 'swe' };

const mapper = (liste) => {
  const out = [];
  for (const t of liste) {
    const nom = t.trim();
    for (const d of MAP[nom] || [nom]) if (!out.includes(d)) out.push(d);
  }
  return out;
};

const parseFrontmatter = (texte) => {
  const m = texte.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!m) return [{}, texte];
  const fm = {};
  for (const ligne of m[1].split(/\r?\n/)) {
    const c = ligne.match(/^(\w[\w-]*)\s*:\s*(.*)$/);
    if (c) fm[c[1]] = c[2].trim();
  }
  return [fm, texte.slice(m[0].length)];
};

const generer = (fichier) => {
  const [fm, corps] = parseFrontmatter(readFileSync(join(SRC, fichier), 'utf8'));
  const lignes = ['---'];
  lignes.push(`name: ${fm.name || fichier.replace(/\.md$/, '')}`);
  if (fm.description) lignes.push(`description: ${fm.description}`);
  if (fm.model && MODELES[fm.model]) lignes.push(`model: ${MODELES[fm.model]}`);
  let outils = null;
  if (fm.tools) outils = mapper(fm.tools.split(','));
  else if (fm.disallowedTools) {
    const interdits = mapper(fm.disallowedTools.split(','));
    outils = DEFAUT.filter((t) => !interdits.includes(t));
  }
  if (outils) lignes.push(`allowed-tools: ${outils.join(', ')}`);
  lignes.push('---');
  return lignes.join('\n') + '\n\n' + MARQUEUR + '\n\n' + corps.replace(/^\n+/, '');
};

const sources = readdirSync(SRC).filter((f) => f.endsWith('.md'));
const attendus = new Map(sources.map((f) => [f, generer(f)]));

let erreurs = 0;
const genere = existsSync(DST) ? readdirSync(DST).filter((f) => f.endsWith('.md')) : [];
for (const f of genere) {
  if (!attendus.has(f)) {
    if (check) { console.log(`ORPHELIN ${f}`); erreurs++; }
    // En mode écriture, on ne supprime pas : signaler seulement.
    else console.log(`Avertissement : .devin/agents/${f} est orphelin (pas de source .claude).`);
  }
}
for (const [f, contenu] of attendus) {
  const cible = join(DST, f);
  const actuel = existsSync(cible) ? readFileSync(cible, 'utf8') : null;
  if (check) {
    if (actuel === null) { console.log(`MANQUANT ${f}`); erreurs++; }
    else if (actuel !== contenu) { console.log(`DIFFÈRE ${f}`); erreurs++; }
  } else if (actuel !== contenu) {
    mkdirSync(DST, { recursive: true });
    writeFileSync(cible, contenu, 'utf8');
    console.log(`${actuel === null ? 'créé' : 'mis à jour'} ${f}`);
  }
}
if (check) {
  if (erreurs) { console.log(`${erreurs} écart(s)`); process.exit(1); }
  console.log(`${attendus.size} agent(s) synchronisés, rien à changer.`);
}
