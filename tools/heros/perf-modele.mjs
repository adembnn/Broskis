// Coût de rendu du MODÈLE seul, sans le hasard d'un combat (fiche #36) : appels de dessin et triangles d'une image, héros et adversaire
// immobiles, temps gelé, même carte, même caméra. Comparé entre le Knight (défaut) et The Local Kid.
//   node tools/heros/perf-modele.mjs [--map archipel] [--port 5393] [--out reports/heros/perf-modele.txt]
// Sortie : une ligne par modèle : appels / triangles d'UNE image du jeu (toutes passes : ombre, scène, contours, post-traitement),
// puis le détail du modèle du joueur 1 : meshes, triangles de géométrie, coques de contour, textures, mémoire vidéo estimée.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const MAP = opt('--map', 'archipel');
const PORT = opt('--port', '5393');
const ROOT = opt('--root', '.');
const url = (h) => `http://localhost:${PORT}/${h === 'none' ? '' : `?hero=${h}`}`;
const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', PORT, '--strictPort'], { stdio: 'ignore', cwd: ROOT });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const lines = [];
for (const hero of ['none', 'localkid', 'localkid-girl']) {
  const ctx = await browser.newContext({ viewport: { width: 832, height: 384 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  await page.goto(url(hero), { waitUntil: 'load', timeout: 60000 });
  await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 60000 });
  await page.evaluate(async ({ map }) => {
    const { PERSOS } = await import('/src/gameplay/catalogue/persos.ts');
    window.gameHooks.startMatch({ fighters: [PERSOS[1], PERSOS[3]], vsAI: true, difficulty: 'medium', seed: 11, map });
    window.__fast = 8;
  }, { map: MAP });
  await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 90000 });
  await page.waitForFunction(() => window.__fighters?.rigs?.[0]?.animator, null, { timeout: 60000 });
  await page.waitForTimeout(1500);
  const r = await page.evaluate(async () => {
    window.__fast = 1e-6;
    const T = window.ctx.three, rd = T.renderer;
    await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res)));
    rd.info.autoReset = false; rd.info.reset();
    const N = 12;
    await new Promise((res) => { let i = 0; const f = () => (++i >= N ? res() : requestAnimationFrame(f)); requestAnimationFrame(f); });
    const calls = rd.info.render.calls / N, tris = rd.info.render.triangles / N;
    rd.info.autoReset = true;
    const rig = window.__fighters.rigs[0];
    let meshes = 0, shells = 0, geoTris = 0, bones = new Set(), tex = new Set(), vramBytes = 0;
    rig.root.traverse((o) => {
      if (o.isSkinnedMesh) {
        if (o.userData.isOutline) { shells++; return; }
        if (!o.visible) return;
        meshes++; geoTris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
        o.skeleton.bones.forEach((b) => bones.add(b.name));
        const m = o.material; if (m.map && !tex.has(m.map.image)) { tex.add(m.map.image); const im = m.map.image; vramBytes += (im.width || 0) * (im.height || 0) * 4 * 1.33; }
      }
    });
    return { calls: +calls.toFixed(1), tris: Math.round(tris), meshes, shells, geoTris: Math.round(geoTris), bones: bones.size, textures: tex.size, vramMo: +(vramBytes / 1048576).toFixed(2) };
  });
  lines.push(`${hero === 'none' ? 'Knight (défaut)' : hero}  ${MAP} : une image = ${r.calls} appels de dessin, ${r.tris} triangles | modèle du J1 : ${r.meshes} meshes + ${r.shells} coques, ${r.geoTris} triangles de géométrie, ${r.bones} os, ${r.textures} texture(s), ~${r.vramMo} Mo de mémoire vidéo`);
  console.log(lines[lines.length - 1]);
  await ctx.close();
}
await browser.close();
server?.kill();
if (args.includes('--out')) writeFileSync(opt('--out', 'reports/heros/perf-modele.txt'), lines.join('\n') + '\n');
