// Build of the pipeline-3d spike (issue #23): extracts the colour palette from
// src/art/tokens.js + the weapon palettes of src/gameplay/catalogue/armes.ts,
// runs the 3 Blender scripts headless, optimises each GLB with gltf-transform
// (meshopt) and writes reports/pipeline-3d/mesures.json.
// Usage : node tools/pipeline-3d/build.mjs   (from the repo root)
import { execFileSync, execSync } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';
import { performance } from 'node:perf_hooks';

const BLENDER = 'C:\\Program Files\\Blender Foundation\\Blender 5.0\\blender.exe';
const GLTF_VERSION = '4.5.0'; // pinned, published 2026-09-01 (>= 7 days old)
const OUT = 'tools/pipeline-3d/out';
const DIST = 'public/assets/armes-3d';
const REPORT = 'reports/pipeline-3d';
const OBJETS = ['frying_pan', 'stapler', 'rubber_duck'];

mkdirSync(OUT, { recursive: true });
mkdirSync(DIST, { recursive: true });
mkdirSync(REPORT, { recursive: true });

// --- Palette : tokens.js (source de vérité) + palettes des armes du catalogue --
const armesSrc = readFileSync('src/gameplay/catalogue/armes.ts', 'utf8');
function paletteOf(id) {
  const i = armesSrc.indexOf(`id: '${id}'`);
  const m = armesSrc.slice(i).match(/palette:\s*\[([^\]]+)\]/);
  return m[1].match(/'#[0-9A-Fa-f]{6}'/g).map((s) => s.slice(1, -1));
}
const [panC1, panC2] = paletteOf('preset-frying-pan');
const [staC1, staC2] = paletteOf('preset-stapler');
const [duckC1, duckC2] = paletteOf('preset-rubber-duck');
const tokSrc = readFileSync('src/art/tokens.js', 'utf8');
const tok = (n) => tokSrc.match(new RegExp(`${n}\\s*=\\s*'(#[0-9A-Fa-f]{6})'`))?.[1];
const colors = {
  encre: tok('ENCRE'),
  vinyle: tok('VINYLE'),
  'arme-pan-corps': panC1,
  'arme-pan-fond': panC2,
  'arme-pan-manche': '#3A3F4A', // dark grip, between pan tones and encre
  'arme-stapler-corps': staC1,
  'arme-stapler-metal': '#8A8F98', // metal rail reads silver (catalogue #111111 is too dark to read)
  'arme-duck-corps': duckC1,
  'arme-duck-bec': duckC2,
};
if (Object.values(colors).some((c) => !c)) throw new Error('Palette incomplète : tokens.js ou catalogue modifié ?');
writeFileSync(`${OUT}/palette.json`, JSON.stringify({ colors }, null, 2));
console.log(`Palette : ${Object.keys(colors).length} couleurs (tokens.js + catalogue)`);

// --- Blender headless --------------------------------------------------------
function run(cmd, args) {
  return execFileSync(cmd, args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 300000 });
}

const mesures = {};
for (const nom of OBJETS) {
  const raw = `${OUT}/${nom}.glb`;
  const opt = `${DIST}/${nom}.glb`;
  const png = `${REPORT}/captures/blender-${nom}.png`;
  mkdirSync(`${REPORT}/captures`, { recursive: true });
  const t0 = performance.now();
  const log = run(BLENDER, ['--background', '--factory-startup', '--python',
    resolve(`tools/pipeline-3d/${nom}.py`), '--', resolve(`${OUT}/palette.json`), resolve(raw), resolve(png)]);
  const blenderSec = +((performance.now() - t0) / 1000).toFixed(1);
  const tris = +(log.match(/TRIS (\d+)/)?.[1] ?? -1);
  console.log(`${nom}: ${tris} triangles, Blender ${blenderSec}s`);

  execSync(`npx -y @gltf-transform/cli@${GLTF_VERSION} optimize "${raw}" "${opt}" --compress meshopt --texture-compress webp --simplify false`, { stdio: 'pipe' });

  const csv = execSync(`npx -y @gltf-transform/cli@${GLTF_VERSION} inspect "${opt}" --format csv`, { encoding: 'utf8' })
    .replace(/\x1b\[[0-9;]*m/g, '');
  // Sections CSV : " SCENES"/" MESHES"/... puis une ligne d'en-tête, puis les lignes "#,...".
  function rows(section) {
    const m = csv.match(new RegExp(`${section}\\s*\n[─\\s]*\n([^\\n]*)\n([\\s\\S]*?)(?=\n\n\n|$)`));
    if (!m) return [];
    const head = m[1].split(',');
    return m[2].split('\n').filter((l) => /^\d+,/.test(l.trim())).map((l) => {
      const v = l.split(',');
      return Object.fromEntries(head.map((h, i) => [h, v[i]]));
    });
  }
  const meshes = rows('MESHES');
  const textures = rows('TEXTURES');
  mesures[nom] = {
    triangles: tris,
    vertices: meshes.reduce((a, m) => a + (+m.vertices || 0), 0) || null,
    meshes: meshes.length || null,
    drawCalls: meshes.reduce((a, m) => a + (+m.meshPrimitives || 0), 0) || null,
    materials: rows('MATERIALS').length || null,
    texturePx: textures[0]?.resolution ?? null,
    brutKo: +(statSync(raw).size / 1024).toFixed(1),
    optimiseKo: +(statSync(opt).size / 1024).toFixed(1),
    blenderSec,
  };
}
writeFileSync(`${REPORT}/mesures.json`, JSON.stringify(mesures, null, 2));
console.log(JSON.stringify(mesures, null, 2));
