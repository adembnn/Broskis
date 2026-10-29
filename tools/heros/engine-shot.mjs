// Prend des captures du héros dans le VRAI moteur (fiche #36) : même lumière, mêmes matériaux, mêmes contours que le jeu.
//   node tools/heros/engine-shot.mjs --mode inventory --hero localkid [--out reports/heros/inventaire] [--size 768x768]
//   node tools/heros/engine-shot.mjs --mode poses     --hero localkid
//   node tools/heros/engine-shot.mjs --mode game      --hero localkid --map archipel --size 832x384 [--tag nom]
// --hero : localkid | localkid-up | none (Knight par défaut, pour comparer).  --map : archipel | pool (pool : branche proto/ar-fond-jeu).
// Sorties : <out>/<mode>-<hero>-<nom>.png (+ mesures.json pour --mode game : couleurs du sweat et du sol, contraste dans les 4 modes de vision).
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const MODE = opt('--mode', 'inventory');
const HERO = opt('--hero', 'localkid');
const MAP = opt('--map', 'archipel');
const [W, H] = opt('--size', MODE === 'game' || MODE === 'measure' ? '832x384' : '768x768').split('x').map(Number);
const PORT = opt('--port', '5391');
const TAG = opt('--tag', '');
const DPR = +opt('--dpr', '1');
const OUT = opt('--out', `reports/heros/${MODE === 'game' ? 'moteur' : MODE}`);
const SHOWHUD = MODE === 'game';
const ROOT = opt('--root', '.');
mkdirSync(OUT, { recursive: true });
const url = `http://localhost:${PORT}/${HERO === 'none' ? '' : `?hero=${HERO}`}`;
const up = async () => { try { return (await fetch(`http://localhost:${PORT}/`)).ok; } catch { return false; } };
let server;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', PORT, '--strictPort'], { stdio: 'ignore', cwd: ROOT });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const context = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR, ...(W < 900 && (MODE === 'game' || MODE === 'measure') ? { isMobile: true, hasTouch: true } : {}) });
const page = await context.newPage();
const errs = [];
page.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
await page.goto(url, { waitUntil: 'load', timeout: 60000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 60000 });
await page.evaluate(async ({ map }) => {
  const { PERSOS } = await import('/src/gameplay/catalogue/persos.ts');
  window.gameHooks.startMatch({ fighters: [PERSOS[1], PERSOS[3]], vsAI: true, difficulty: 'medium', seed: 11, map });
  window.__fast = 8;
}, { map: MAP });
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 90000 });
await page.waitForFunction(() => window.__fighters?.rigs?.[0]?.animator, null, { timeout: 60000 });
const shot = async (name) => { const f = `${OUT}/${MODE}-${HERO}-${MAP}${TAG ? '-' + TAG : ''}-${name}.png`; await page.screenshot({ path: f }); return f; };
const frames = (n = 3) => page.evaluate((n) => new Promise((r) => { let i = 0; const f = () => (++i >= n ? r() : requestAnimationFrame(f)); requestAnimationFrame(f); }), n);

if (MODE === 'measure') {
  // mesure du contraste : le héros immobile en terrain dégagé, caméra du jeu inchangée, HUD masqué ; boîte écran du héros dans mesures-*.json
  // on attend du TEMPS DE JEU (pas du temps réel : en 1600x900 le rendu logiciel est lent) : l'effet blanc d'apparition du héros doit être fini
  const t0 = await page.evaluate(() => { window.__fast = 4; return window.ctx.loop.time; });
  await page.waitForFunction((t0) => window.ctx.loop.time - t0 > 3.6, t0, { timeout: 120000 });
  await page.addStyleTag({ content: '#app *{visibility:hidden !important} #app canvas{visibility:visible !important}' });
  // l'objet tenu (carte orange du jeu) est masqué pour la mesure : seule la couleur du sweat compte
  await page.evaluate(() => { const T = window.ctx.three, rig = window.__fighters.rigs[0];
    window.ctx.loop.addSystem('mesureSansArme', () => { for (const s of [rig.handSlotR, rig.handSlotL]) s?.children.forEach((c) => { c.visible = false; }); for (const o of T.scene.children) if (o.name.startsWith('latk-')) o.visible = false; }, 900); });
  // temps gelé, héros au point d'apparition, caméra du jeu : on balaie 6 poses (la lumière tombe autrement sur le sweat à chaque pose)
  await page.evaluate(() => {
    window.__fast = 1e-6;
    const a = window.__fighters.rigs[0].animator;
    if (!a.__orig) { a.__orig = { play: a.play.bind(a), playUpper: a.playUpper.bind(a), update: a.update.bind(a) }; a.play = () => {}; a.playUpper = () => {}; a.update = () => {}; }
  });
  const results = [];
  const poses = [['idle', 0.35], ['run', 0.12], ['run', 0.5], ['jumpAir', 0.2], ['shoot1h', 0.18], ['guardHold', 0.3], ['hit', 0.2]];
  for (let k = 0; k < poses.length; k++) {
    const [name, t] = poses[k];
    await page.evaluate(({ name, t }) => {
      const a = window.__fighters.rigs[0].animator;
      if (!a.has(name)) return;
      a.__orig.play(name, { loop: true, restart: true, fade: 0 });
      for (const [n, ac] of a.actions) { if (n === name) { ac.enabled = true; ac.stopFading(); ac.setEffectiveWeight(1); ac.play(); ac.paused = false; ac.time = t; ac.timeScale = 1e-9; } else { ac.stopFading(); ac.stop(); } }
      a.mixer.update(0);
    }, { name, t });
    await frames(6);
    const box = await page.evaluate(() => {
      const rig = window.__fighters.rigs[0], T = window.ctx.three, cam = T.cameras[0];
      rig.container.updateMatrixWorld(true);
      const B = rig.container.position.constructor;
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      rig.root.traverse((o) => { if (o.isSkinnedMesh && !o.userData.isOutline) { o.skeleton.update(); const pos = o.geometry.attributes.position; const t = new B(); for (let i = 0; i < pos.count; i += 3) { o.getVertexPosition(i, t); t.applyMatrix4(o.matrixWorld).project(cam); const px = (t.x * 0.5 + 0.5) * innerWidth, py = (-t.y * 0.5 + 0.5) * innerHeight; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py); } } });
      return { x0, y0, x1, y1, w: innerWidth, h: innerHeight, dpr: devicePixelRatio, hero: rig.container.position.toArray(), cam: cam.position.toArray() };
    });
    const f = await shot(`pose-${name}${t > 0.4 ? 'B' : ''}`);
    results.push({ file: f, box, pose: name });
  }
  writeFileSync(`${OUT}/mesures-${HERO}-${MAP}${TAG ? '-' + TAG : ''}.json`, JSON.stringify(results, null, 1));
} else if (MODE === 'game') {
  // vrai combat : le joueur 1 (le héros) court un peu, puis capture ; l'adversaire est l'IA du jeu
  await page.evaluate(() => { window.__fast = 1; });
  const mes = [];
  for (let k = 0; k < 4; k++) {
    await page.evaluate((k) => {
      const h = window.gameHooks;
      for (const a of ['left', 'right', 'up', 'down']) h.input(0, a, false);
      const dirs = [['up'], ['left', 'up'], ['right'], ['down', 'right']];
      for (const a of dirs[k]) h.input(0, a, true);
    }, k);
    await page.waitForTimeout(900);
    const f = await shot(`jeu${k}`);
    mes.push(f);
  }
  await page.evaluate(() => { for (const a of ['left', 'right', 'up', 'down']) window.gameHooks.input(0, a, false); });
  writeFileSync(`${OUT}/erreurs-${HERO}-${MAP}${TAG ? "-" + TAG : ""}.json`, JSON.stringify(errs, null, 1));
} else {
  // hors jeu : temps gelé, caméra pilotée
  await page.addStyleTag({ content: '#app *{visibility:hidden !important} #app canvas{visibility:visible !important}' });
  await page.evaluate(() => {
    window.__fast = 1e-6;
    const F = window.__fighters, rig = F.rigs[0], ctx = window.ctx, T = ctx.three;
    const V3 = rig.container.position.constructor;
    window.__cam = { target: new V3(), pos: new V3(), on: false };
    // décor autour du héros masqué (murs, tonneaux, ruines) : on ne garde que le sol, le ciel et le héros
    for (const g of T.scene.children) if (g.name.startsWith('map-')) for (const c of g.children) { if (!['map-tiles', 'map-deck', 'plateau_socle'].includes(c.name) && !c.name.includes('socle')) c.visible = false; }
    // l'objet tenu masquerait le corps
    ctx.loop.addSystem('heroCam', () => { for (const s of [rig.handSlotR, rig.handSlotL]) s?.children.forEach((c) => { c.visible = false; }); for (const o of T.scene.children) if (o.name.startsWith('latk-')) o.visible = false; const c = window.__cam; if (!c.on) return; T.cameras[0].position.copy(c.pos); T.cameras[0].lookAt(c.target); T.cameras[0].updateMatrixWorld(); }, 900);
    // le gel du temps : on pilote le mixeur à la main
    const a = rig.animator;
    if (!a.__orig) { a.__orig = { play: a.play.bind(a), playUpper: a.playUpper.bind(a), update: a.update.bind(a) }; a.play = () => {}; a.playUpper = () => {}; a.update = () => {}; }
  });
  const setClip = (name, t) => page.evaluate(({ name, t }) => {
    const rig = window.__fighters.rigs[0], a = rig.animator;
    if (!a.has(name)) return false;
    a.__orig.play(name, { loop: true, restart: true, fade: 0 });
    for (const [n, ac] of a.actions) { if (n === name) { ac.enabled = true; ac.stopFading(); ac.setEffectiveWeight(1); ac.play(); ac.paused = false; ac.time = t; ac.timeScale = 1e-9; } else { ac.stopFading(); ac.stop(); } }
    a.mixer.update(0);
    return true;
  }, { name, t });
  // vue : cible = os (ou hauteur du modèle), azimut (0 = de face, 90 = côté gauche du perso), élévation, distance, fov
  const view = (target, az, el, dist, fov) => page.evaluate(({ target, az, el, dist, fov }) => {
    const rig = window.__fighters.rigs[0], ctx = window.ctx, T = ctx.three, c = window.__cam;
    rig.container.updateMatrixWorld(true);
    const V3 = c.pos.constructor;
    const f = new V3(); rig.root.getWorldDirection(f); f.y = 0; f.normalize();
    const t = new V3();
    if (typeof target === 'string') { const b = rig.root.getObjectByName(target); b.getWorldPosition(t); } else { rig.root.getWorldPosition(t); t.y += target[0]; }
    if (Array.isArray(target) === false && typeof target === 'string') { /* repère d'os : le centre de la forme est décalé, voir cible */ }
    c.target.copy(t);
    const a = (az * Math.PI) / 180, e = (el * Math.PI) / 180;
    const left = new V3(f.z, 0, -f.x);        // gauche du perso
    const d = f.clone().multiplyScalar(Math.cos(a) * Math.cos(e)).add(left.clone().multiplyScalar(Math.sin(a) * Math.cos(e))).add(new V3(0, Math.sin(e), 0));
    c.pos.copy(t).addScaledVector(d, dist);
    c.on = true;
    if (fov) { T.cameras[0].fov = fov; T.cameras[0].updateProjectionMatrix(); }
    return { f: f.toArray(), h: t.y };
  }, { target, az, el, dist, fov });

  if (MODE === 'inventory') {
    await setClip('idle', 0.3);
    // hauteurs en mètres de jeu (modèle x 0,7) : tête ~1,24 ; poitrine ~0,75 ; pieds ~0,05
    const H_BODY = 0.78, H_HEAD = 1.24;
    const views = [
      ['face', [H_BODY + 0.28], 0, 6, 3.6, 28], ['dos', [H_BODY + 0.28], 180, 6, 3.6, 28], ['profil', [H_BODY + 0.28], 90, 4, 3.6, 28],
      ['trois-quarts', [H_BODY + 0.28], 38, 14, 3.6, 28], ['trois-quarts-dos', [H_BODY + 0.28], 145, 18, 3.6, 28],
      ['masque', [H_HEAD], 12, 8, 1.35, 28], ['masque-profil', [H_HEAD], 80, 8, 1.35, 28], ['dessus', [H_BODY + 0.28], 20, 62, 3.4, 28],
      ['mains', [0.78], 20, 22, 2.2, 28], ['baskets', [0.12], 30, 14, 1.9, 28],
    ];
    for (const [n, tg, az, el, dist, fov] of views) { await view(tg, az, el, dist, fov); await frames(4); await shot(n); }
  } else if (MODE === 'poses') {
    const poses = [['idle', 0.35], ['run', 0.12], ['jumpAir', 0.2], ['shoot1h', 0.18], ['guardHold', 0.3], ['hit', 0.2], ['cheer', 0.6], ['raise', 0.7]];
    for (const [p, t] of poses) {
      for (const [vn, az, el] of [['av', 35, 12], ['ar', 150, 14]]) {
        const ok = await setClip(p, t);
        if (!ok) { console.warn('clip absent :', p); continue; }
        await view([0.86], az, el, 3.3, 28); await frames(4); await shot(`${p}-${vn}`);
      }
    }
  }
}
console.log('erreurs console :', errs.length ? errs.join(' | ') : 'aucune');
await browser.close();
server?.kill();
