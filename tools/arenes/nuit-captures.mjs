// Passe de NUIT de la piscine (fiche #13) : captures du VRAI moteur (Chromium + Playwright), une variante à la fois. Dérivé de fond-jeu.mjs.
// Usage : node tools/arenes/nuit-captures.mjs --nuit A|B|C|ref [--out reports/arenes-v1/nuit/A] [--port 5201] [--fond c4]
//   --nuit ref : la piscine actuelle (sans `?nuit`). Fichiers : fond-nuit<X>_<taille>_cap<deg>[_sans-hud|_nofond|_nohero].png (X = A, B, C ou Ref).
// Ci-dessous : l'en-tête d'origine (fond-jeu.mjs), valable pour --tailles, --caps, --mesure, --passif, --extra.
// Usage d'origine : node tools/arenes/fond-jeu.mjs --fond c4 [--decor3d] [--sans-fond] [--out reports/arenes-v1/fond360/jeu/c4] [--port 5192]
//                                       [--tailles 832x384,1600x900] [--caps 0,90,180,270] [--mesure [--passif]] [--extra "&rep=4&pied=-4"]
//   --fond cN    : `?map=pool&fond=cN` (panorama du candidat, piscine SANS décor lointain 3D)
//   --decor3d    : `?map=pool&decor=3d` (référence : l'ancienne piscine avec son décor lointain 3D, pas de panorama)
//   --sans-fond  : `?map=pool` seul (piscine sans décor lointain et sans panorama)
// Pour chaque taille et chaque cap (direction de la caméra autour du héros : 0° = vers +x, 90° = vers +z, 180° = vers -x, 270° = vers -z) :
//   fond-<tag>_<taille>_cap<deg>.png (avec l'interface) et ..._sans-hud.png ; attend phase 'fight', carte chargée et panorama posé.
// 832x384 = téléphone (tactile émulé, densité 1 : on juge la netteté en pixels CSS) ; 1600x900 = bureau.
// Écrit aussi <out>/console.json (erreurs et avertissements de la console, réponses HTTP >= 400) et <out>/rendu.json (appels de dessin, triangles).
// Lance son propre `vite` (dev) et l'arrête à la fin (seulement le PID lancé ici). Aucun appel réseau externe, aucun LLM.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const ROOT = join(import.meta.dirname, '..', '..');
const FOND = opt('--fond', 'c4');
const NUIT = opt('--nuit', 'ref');
const DECOR3D = args.includes('--decor3d');
const SANS_FOND = args.includes('--sans-fond');
const TAG = 'nuit' + (NUIT === 'ref' ? 'Ref' : NUIT.toUpperCase());
if (!TAG) { console.error('Donner --fond cN, --decor3d ou --sans-fond'); process.exit(2); }
const OUT = join(ROOT, opt('--out', `reports/arenes-v1/nuit/${TAG}`));
const PORT = +opt('--port', '5201');
const TAILLES = opt('--tailles', '832x384,1600x900').split(',').map((s) => s.split('x').map(Number));
const CAPS = opt('--caps', '0,90,180,270').split(',').map(Number);
const EXTRA = opt('--extra', '');
const PASSIF = args.includes('--passif');   // adversaire immobile (P2 humain sans entrée, vue solo) : ni tirs, ni secousses de caméra entre deux images de mesure
const VERMILLON = args.includes('--vermillon');   // héros recoloré en vermillon #AF430B (le vrai héros n'existe pas encore : on repeint le rouge du Knight, le casque reste gris)
const MESURE = args.includes('--mesure');   // ajoute, à 832x384, les images _nofond (panorama caché) et _nohero (héros caché) pour fond_mesures.py
const QUERY = `?map=pool&demo=1&q=${opt('--q', 'high')}` + (DECOR3D ? '&decor=3d' : FOND ? `&fond=${FOND}` : '') + (NUIT === 'ref' ? '' : `&nuit=${NUIT}`) + EXTRA;
const URL = `http://localhost:${PORT}/${QUERY}`;
mkdirSync(OUT, { recursive: true });

const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server = null;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { cwd: ROOT, stdio: 'ignore' });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const log = [];
const rendu = {};

async function ouvrir(width, height) {
  const tel = width < 900;
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1, isMobile: tel, hasTouch: tel });
  const page = await context.newPage();
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') log.push(`${width}: ${m.type()}: ${m.text().slice(0, 300)}`); });
  page.on('pageerror', (e) => log.push(`${width}: pageerror: ${String(e).slice(0, 300)}`));
  page.on('response', (r) => { if (r.status() >= 400) log.push(`${width}: http ${r.status()} ${r.url()}`); });
  await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
  return { context, page };
}

async function demarrer(page) {
  await page.evaluate((passif) => { window.gameHooks.setSeed(7); window.gameHooks.startMatch(passif ? { vsAI: false, split: false, map: 'pool' } : { vsAI: true, difficulty: 'easy', map: 'pool' }); }, PASSIF);
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
  await page.waitForFunction(() => window.__mapInfo?.()?.loaded === true, null, { timeout: 60000 });
  if (FOND) await page.waitForFunction(() => !!window.ctx.three.scene.getObjectByName('lsky-panorama'), null, { timeout: 60000 });
  if (VERMILLON) await page.evaluate(() => {   // le rouge du torse est dans la texture de palette (teinte d'équipe) : on remplace ses texels rouges par du vermillon #AF430B (linéaire 0,429 / 0,056 / 0,0033), tons conservés
    const done = new Set();
    window.ctx.three.scene.traverse((o) => { if (!o.name.startsWith('fighter-')) return; o.traverse((c) => { for (const m of [].concat(c.material ?? [])) {
      if (!m?.isMeshToonMaterial || done.has(m)) continue; done.add(m);
      const prev = m.onBeforeCompile; const cle = m.customProgramCacheKey?.bind(m);
      m.onBeforeCompile = (sh, r) => { prev.call(m, sh, r); sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nif (diffuseColor.r > 1.5 * diffuseColor.g && diffuseColor.r > 2.0 * diffuseColor.b) diffuseColor.rgb = vec3(0.429, 0.056, 0.0033) * (diffuseColor.r / 0.745);'); };
      m.customProgramCacheKey = () => (cle ? cle() : '') + 'vermillon'; m.needsUpdate = true;
    } }); });
    window.__vermillon = done.size;
  });
  if (NUIT !== 'ref') await page.waitForFunction(() => !!window.__nuitDecor, null, { timeout: 60000 });   // anneau de décor chargé (textures)
  await sleep(1500);
}

// Héros en (0, 0), adversaire à 7 m dans la direction du cap ; la caméra de jeu se cale derrière le héros, face à l'adversaire.
async function viser(page, capDeg) {
  await page.evaluate((deg) => {
    const a = (deg * Math.PI) / 180, s = window.ctx.state;
    const hero = [0, -0.97, 0], opp = [7 * Math.cos(a), -0.9, 7 * Math.sin(a)];
    clearInterval(window.__figer);
    const poser = () => { s.players[0].pos = [...hero]; s.players[1].pos = [...opp]; };
    poser(); window.__figer = setInterval(poser, 30);
  }, capDeg);
  await sleep(3200); // la caméra se cale sur l'axe vers l'adversaire
}

for (const [w, h] of TAILLES) {
  const { context, page } = await ouvrir(w, h);
  await demarrer(page);
  for (const cap of CAPS) {
    await viser(page, cap);
    const base = join(OUT, `fond-${TAG}_${w}x${h}_cap${cap}`);
    await page.screenshot({ path: `${base}.png` });
    await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'hidden'; });
    if (MESURE && w < 900) { await page.evaluate(() => { window.ctx.loop.timeScale = 0; }); await sleep(400); } // monde gelé : les 3 images de mesure ne diffèrent que par l'objet caché
    await page.screenshot({ path: `${base}_sans-hud.png` });
    // Images de mesure (832x384 seulement) : le même cadre sans panorama (masque du fond), puis sans le héros (masque du héros).
    if (MESURE && w < 900) {
      // panorama caché ET fond de scène magenta : tout pixel qui devient magenta était du panorama (un fond sombre ressemble trop à la peinture pour un simple écart)
      await page.evaluate(() => { const sc = window.ctx.three.scene; const o = sc.getObjectByName('lsky-panorama'); if (o) o.visible = false; window.__bg = sc.background; sc.background = new sc.fog.color.constructor(1, 0, 1); window.ctx.three.renderer.setClearColor(0xff00ff); });
      await sleep(250);
      await page.screenshot({ path: `${base}_nofond.png` });
      await page.evaluate(() => { const sc = window.ctx.three.scene; const o = sc.getObjectByName('lsky-panorama'); if (o) o.visible = true; sc.background = window.__bg; });
      const nom = await page.evaluate(() => {
        // le héros = le combattant (fighter-*) le plus proche de state.players[0].pos (l'identifiant du conteneur ne suit pas l'ordre des joueurs)
        const sc = window.ctx.three.scene, p0 = window.ctx.state.players[0].pos; let hero = null, best = 1e9; const v = new window.ctx.three.camera.position.constructor();
        sc.traverse((o) => { if (o.name.startsWith('fighter-') && !o.name.includes('/')) { o.getWorldPosition(v); const d = Math.hypot(v.x - p0[0], v.z - p0[2]); if (d < best) { best = d; hero = o; } } });
        if (hero) { hero.visible = false; window.__heroHide = hero; }
        return hero ? `${hero.name} (a ${best.toFixed(2)} m de players[0])` : null;
      });
      await page.screenshot({ path: `${base}_nohero.png` });
      await page.evaluate(() => { if (window.__heroHide) window.__heroHide.visible = true; });
      // Image d'identifiants (nuit) : carrelage du bassin (matériau M_terrain sous y = -0,05 : sol, pente, parois) en VERT, tout le reste en magenta (héros, accessoires, encre, panorama, faisceaux caches).
      const ids = await page.evaluate(() => {
        const sc = window.ctx.three.scene, rd = window.ctx.three.renderer;
        let key = null; sc.traverse((o) => { if (o.isDirectionalLight && !key) key = o; });
        const Plane = key?.shadow?._frustum?.planes?.[0]?.constructor, V3 = key?.position?.constructor;
        let Basic = null; sc.traverse((o) => { if (!Basic && o.isMesh && o.material?.isMeshBasicMaterial) Basic = o.material.constructor; });
        if (!Plane || !V3 || !Basic) return 'constructeurs introuvables';
        rd.localClippingEnabled = true;
        const vert = new Basic({ color: 0x00ff00, toneMapped: false, fog: false, clippingPlanes: [new Plane(new V3(0, -1, 0), -0.05)] });
        const mag = new Basic({ color: 0xff00ff, toneMapped: false, fog: false });
        window.__idSave = [];
        sc.traverse((o) => {
          if (o.name === 'nuit-rig') { window.__idSave.push([o, 'vis', o.visible]); o.visible = false; return; }
          if (!o.isMesh) return;
          if (!o.name.startsWith('pool-')) { window.__idSave.push([o, 'vis', o.visible]); o.visible = false; return; }   // combattants, projectiles, panorama : cachés (un objet hors décor recouvrait tout l'écran en magenta)
          window.__idSave.push([o, 'mat', o.material]);
          o.material = (o.name === 'pool-M_terrain-proche' || o.name === 'pool-M_terrain-loin') ? vert : mag;
        });
        const pano = sc.getObjectByName('lsky-panorama'); if (pano) { window.__idSave.push([pano, 'vis', pano.visible]); pano.visible = false; }
        window.__idBg = sc.background; sc.background = new sc.fog.color.constructor(1, 0, 1);
        return 'ok';
      });
      if (ids !== 'ok') log.push(`mesure: ${ids}`);
      await sleep(250);
      await page.screenshot({ path: `${base}_ids.png` });
      await page.evaluate(() => { const sc = window.ctx.three.scene; for (const [o, k, v] of window.__idSave) { if (k === 'vis') o.visible = v; else o.material = v; } sc.background = window.__idBg; window.ctx.three.renderer.localClippingEnabled = false; });
      if (!nom) log.push('mesure: héros introuvable (fighter-*)');
      await page.evaluate(() => { window.ctx.loop.timeScale = 1; });
    }
    await page.evaluate(() => { window.ctx.three.uiRoot.style.visibility = 'visible'; });
  }
  rendu[`${w}x${h}`] = await page.evaluate(() => {
    const r = window.ctx.three.renderer; const sc = window.ctx.three.scene;
    const pano = sc.getObjectByName('lsky-panorama');
    const lum = []; sc.traverse((o) => { if (o.isLight && o.visible) lum.push(o.type + (o.castShadow ? '+ombre' : '')); });
    return { lumieres: lum, exposition: r.toneMappingExposure, info: { ...r.info.render }, programmes: r.info.programs?.length ?? null, panorama: pano ? { triangles: pano.geometry.index ? pano.geometry.index.count / 3 : null, positionY: pano.position.y } : null };
  });
  await page.evaluate(() => clearInterval(window.__figer));
  await context.close();
}

writeFileSync(join(OUT, 'console.json'), JSON.stringify({ url: URL, console: log.slice(0, 60) }, null, 2));
writeFileSync(join(OUT, 'rendu.json'), JSON.stringify(rendu, null, 2));
console.log(JSON.stringify({ url: URL, console: log.slice(0, 20), rendu }, null, 2));
await browser.close();
server?.kill();
