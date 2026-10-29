// Audit piscine (assets 3D) : une capture du VRAI moteur (?map=pool, Chromium/Playwright) par maillage unique du .glb, caméra libre posée devant l'objet,
// à 832x384 (téléphone en paysage) et 1600x900. Les combattants et les effets sont masqués, l'interface aussi : seul le décor tel que le moteur le montre.
// Usage : node tools/arenes/audit-piscine-moteur.mjs [--only nom1,nom2] [--out dossier] [--port 5199] [--sizes 832x384,1600x900] [--q high]
// Entrée : reports/arenes-v1/assets-3d/inventaire.json. Sortie : <out>/<WxH>/NNN_<nom>.jpg + vues d'ensemble. Aucun appel réseau, aucun LLM.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const OUT = join(ROOT, opt('--out', 'reports/arenes-v1/assets-3d/rendus-moteur'));
const PORT = +opt('--port', '5199');
const ONLY = new Set((opt('--only', '') || '').split(',').filter(Boolean));
const SIZES = (opt('--sizes', '832x384,1600x900')).split(',').map((s) => s.split('x').map(Number));
const Q = opt('--q', 'high');
const SKIP = args.includes('--skip-existing');
const INV = JSON.parse(readFileSync(join(ROOT, 'reports/arenes-v1/assets-3d/inventaire.json'), 'utf8'));

const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// un noeud (le premier) par maillage unique
const first = new Map();
for (const n of INV.nodes) for (const mi of n.meshes) if (!first.has(mi)) first.set(mi, n);
const targets = [...first.entries()].sort((a, b) => a[1].node - b[1].node).filter(([, n]) => !ONLY.size || ONLY.has(n.name));

const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];
const resume = [];

for (const [w, h] of SIZES) {
  const tel = w < 900;
  const dirOut = join(OUT, `${w}x${h}`); mkdirSync(dirOut, { recursive: true });
  let context = null, page = null, nShots = 0;
  // (Ré)ouvre le jeu : en 1600x900 le contexte WebGL finit par se perdre après ~5 prises (page blanche) : on rouvre régulièrement et on vérifie chaque image.
  const ouvrir = async () => {
    if (context) await context.close().catch(() => {});
    context = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: tel, hasTouch: tel });
    page = await context.newPage();
    page.on('console', (m) => { if (m.type() === 'error') log.push(`${m.type()}: ${m.text().slice(0, 200)}`); });
    page.on('pageerror', (e) => log.push(`pageerror: ${String(e).slice(0, 200)}`));
    await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&q=${Q}`, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
    await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'pool' }); });
    await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
    await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
    await sleep(2500);
    await page.evaluate(() => {
      const three = window.ctx.three;
      window.__cam = null;
      three.onBeforeView((view) => {
        const c = window.__cam; if (!c) return;
        view.camera.position.set(...c.pos); view.camera.up.set(0, 1, 0); view.camera.lookAt(...c.tgt); view.camera.updateMatrixWorld(true);
      });
      three.uiRoot.style.visibility = 'hidden';
      // bulles de l'animateur et tout calque HTML hors du canvas
      const cv = three.canvas;
      for (const el of document.body.children) if (!el.contains(cv)) el.style.display = 'none';
      for (let p = cv.parentElement; p && p !== document.body; p = p.parentElement) for (const el of p.children) if (!el.contains(cv) && el !== cv) el.style.display = 'none';
      for (const ch of three.scene.children) if (/^(fighter-|latk-)/.test(ch.name)) ch.visible = false;
      window.ctx.state.players[0].pos = [-9, -0.6, 0]; window.ctx.state.players[1].pos = [9, -1.2, 0];
    });
    nShots = 0;
  };
  const shoot = async (name, pos, tgt) => {
    for (let essai = 0; essai < 4; essai++) {
      try {
        if (!page || nShots >= 4) await ouvrir();
        await page.evaluate(([p, t]) => { window.__cam = { pos: p, tgt: t }; }, [pos, tgt]);
        await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(r)))));
        await sleep(150);
        const buf = await page.screenshot({ type: 'jpeg', quality: 92, timeout: 25000 });
        nShots++;
        if (buf.length < 40000) { log.push(`image vide ${name} (${buf.length} o), essai ${essai + 1}`); nShots = 99; continue; }   // page blanche : on rouvre
        writeFileSync(join(dirOut, `${name}.jpg`), buf); return;
      } catch (e) { log.push(`capture ${name} essai ${essai + 1}: ${String(e).slice(0, 80)}`); nShots = 99; await sleep(1000); }
    }
    log.push(`ECHEC ${name}`);
  };
  await ouvrir();
  // vues d'ensemble (mêmes angles que le rapport d'intégration)
  if (!ONLY.size && !(SKIP && existsSync(join(dirOut, 'ens4_vue_haute.jpg')))) {
    await shoot('ens1_longueur', [-14.5, 2.4, 6.5], [4, -0.8, -1]);
    await shoot('ens2_gradins', [0, 1.8, -8.5], [0, 2.5, 11]);
    await shoot('ens3_coin_est', [8, 1.6, 8.5], [-2, 0.5, -4]);
    await shoot('ens4_vue_haute', [-16, 9, 9], [4, -1, -2]);
  }
  // un objet par vue
  const arena = [0, -0.6, 0];
  for (const [mi, n] of targets) {
    const c = n.center, s = n.size;
    const r = Math.max(Math.hypot(s[0], s[1], s[2]) / 2, 0.12);
    let pos, tgt = c;
    const big = ['static_terrain', 'static_ground_outer', 'static_skydome', 'static_moon'];
    if (big.includes(n.name)) {
      const v = { static_terrain: [[-8.5, 2.0, 3.5], [6, -1.2, -1.5]], static_ground_outer: [[-14, 2.5, 9], [18, 0, -4]], static_skydome: [[-12, 1.8, 0], [30, 14, 0]], static_moon: [[0, 1.8, 6], [-60, 40, -150]] }[n.name];
      pos = v[0]; tgt = v[1];
    } else {
      let dx = arena[0] - c[0], dz = arena[2] - c[2]; let l = Math.hypot(dx, dz);
      if (l < 3) { dx = 0.6; dz = 0.8; l = 1; }
      dx /= l; dz /= l;
      let dist = Math.min(Math.max(r / Math.sin((45 / 2) * Math.PI / 180) * 0.95, 1.6), 38);
      if (r > 3 && n.near) {
        // pièce longue ou grande : on cadre une section, le sommet le plus proche du centre de l'arène
        tgt = n.near; dist = Math.min(Math.max(r * 1.2, 6), 12);
        dx = arena[0] - tgt[0]; dz = arena[2] - tgt[2]; l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
      }
      const el = (24 * Math.PI) / 180;
      const o = tgt;
      pos = [o[0] + dx * dist * Math.cos(el), o[1] + dist * Math.sin(el), o[2] + dz * dist * Math.cos(el)];
      // jamais sous la plage ni dans le sol
      if (pos[1] < -1.0) pos[1] = -1.0;
    }
    const name = `${String(mi).padStart(3, '0')}_${n.name}`;
    if (SKIP && existsSync(join(dirOut, `${name}.jpg`))) continue;
    await shoot(name, pos, tgt);
    if (w === SIZES[0][0]) resume.push({ mesh: mi, name: n.name, cam: { pos: pos.map((v) => +v.toFixed(2)), tgt: tgt.map((v) => +v.toFixed(2)) } });
  }
  await context.close();
}
writeFileSync(join(OUT, 'cameras.json'), JSON.stringify({ q: Q, resume, console: log.slice(0, 30) }, null, 1));
console.log('captures', targets.length, 'objets x', SIZES.length, 'tailles ; erreurs console :', log.length);
await browser.close();
server?.kill();
