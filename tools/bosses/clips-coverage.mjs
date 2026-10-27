// Couverture des clips : quels noms de clips le moteur demande (src/scene/animation/pack.ts, fighters/loader.ts,
// fighters/index.ts) et lesquels sont présents dans le GLB d'un boss, avec la durée comparée à l'original (les repères de
// lâcher du moteur sont mesurés sur le clip du pack : une durée différente décalerait l'impact).
// Usage : node tools/bosses/clips-coverage.mjs <boss.glb>     (nécessite tools/bosses/_cache : lancer Blender une fois)
import fs from 'node:fs';

function anims(file) {
  const b = fs.readFileSync(file);
  const jl = b.readUInt32LE(12);
  const j = JSON.parse(b.slice(20, 20 + jl).toString());
  const out = {};
  for (const a of j.animations ?? []) {
    let d = 0;
    for (const c of a.channels) { const acc = j.accessors[a.samplers[c.sampler].input]; d = Math.max(d, acc.max?.[0] ?? 0); }
    out[a.name] = d;
  }
  return out;
}
// le GLB optimisé est compressé (meshopt) : les durées se lisent dans les `max` des accessors, qui restent en clair
const boss = anims(process.argv[2]);
const src = fs.readFileSync('src/scene/animation/pack.ts', 'utf8');
const blk = src.slice(src.indexOf('export const PACK_CLIPS'));
const table = {};
for (const m of blk.slice(0, blk.indexOf('};')).matchAll(/^\s*(\w+):\s*\['(\w+)',\s*'([\w-]+)'\]/gm)) table[m[1]] = [m[2], m[3]];
delete table.runRef;
Object.assign(table, { jumpStart: ['MovementBasic', 'Jump_Start'], jumpAir: ['MovementBasic', 'Jump_Idle'], jumpLand: ['MovementBasic', 'Jump_Land'], walk: ['MovementBasic', 'Walking_A'] });
const own = anims('tools/bosses/_cache/barbarian.glb');
const pack = {};
const rows = [];
const UPPER = new Set(['throwP', 'aim1h', 'shoot1h', 'slam', 'guardUp', 'guardHold', 'guardHit', 'guardCounter', 'bowAim', 'blockHit2', 'melee2hIdle', 'holdA', 'holdB', 'holdC', 'magicRaise', 'useItem', 'interact']);
for (const name of Object.keys(own)) rows.push({ clip: name, source: 'perso KayKit', ref: +own[name].toFixed(3), boss: boss[name] != null ? +boss[name].toFixed(3) : null, role: 'corps' });
for (const [name, [f, c]] of Object.entries(table)) {
  pack[f] ??= anims(`tools/bosses/_cache/pack/Rig_Medium_${f}.glb`);
  rows.push({ clip: name, source: `pack ${f}/${c}`, ref: +(pack[f][c] ?? 0).toFixed(3), boss: boss[name] != null ? +boss[name].toFixed(3) : null, role: UPPER.has(name) ? 'haut du corps (le pack suffit)' : 'corps' });
}
for (const r of rows) {
  r.etat = r.boss != null ? (Math.abs(r.boss - r.ref) < 0.04 ? 'ok durée identique' : 'DURÉE DIFFÉRENTE') : (r.role.startsWith('haut') ? 'non cuit : pack du jeu' : 'MANQUE');
}
console.table(rows.map(({ clip, source, ref, boss, role, etat }) => ({ clip, source, ref, boss, role, etat })));
const custom = Object.keys(boss).filter((n) => !rows.some((r) => r.clip === n));
console.log('clips propres au boss :', custom.join(', '));
console.log('manquants :', rows.filter((r) => r.etat === 'MANQUE').map((r) => r.clip).join(', ') || 'aucun');
