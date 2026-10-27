// Vérifie un boss ANIMÉ dans le VRAI moteur, téléphone en paysage (915×412, HUD tactile) :
//  1. séquence vivante : le boss (IA du jeu) court, tire ; coups reçus via le vrai événement `hit` -> captures rapprochées ;
//  2. clips forcés par leur nom (le temps du jeu est gelé, le clip est balayé image par image) -> planche de contact par
//     clip : visage, queue, oreilles, tissu, mâchoire doivent bouger ;
//  3. mesures : taille monde du boss, appels de dessin, os/clips/morph targets vus par le moteur, mouvement des os extras.
// Usage : node tools/bosses/engine-check2.mjs <nom> [--glb /assets/bosses/x.glb] [--port 5341]
//         [--clips idle,run,hit,boss_slam] [--frames 12] [--cam body|face|side] [--face-clips] [--video] [--tag suffixe]
// Sorties : reports/bosses/moteur2/<nom>[-tag]/  (live-NN.png, <clip>-NN.png, <clip>-planche.png, mesures.json, video.webm)
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, readFileSync, readdirSync, renameSync } from 'node:fs';

const args = process.argv.slice(2);
const nom = args[0] ?? 'gary_rig';
const opt = (k, d) => { const i = args.indexOf(k); return i > 0 ? args[i + 1] : d; };
const glb = opt('--glb', `/assets/bosses/${nom}.glb`);
const PORT = opt('--port', '5341');
const clips = opt('--clips', 'idle,run,hit,cheer,boss_slam,boss_roar').split(',');
const FRAMES = +opt('--frames', 12);
const camMode = opt('--cam', 'body');
const tag = opt('--tag', '');
const OUT = `reports/bosses/moteur2/${nom}${tag ? '-' + tag : ''}`;
mkdirSync(OUT, { recursive: true });
const url = `http://localhost:${PORT}`;
const up = async () => { try { return (await fetch(url)).ok; } catch { return false; } };
let server;
// garde-fou : une séquence vivante bloquée (onglet en arrière-plan, boss hors champ) ne doit pas figer la chaîne entière
setTimeout(() => { console.log('[garde-fou] 6 min dépassées : arrêt'); server?.kill(); process.exit(3); }, +opt('--max-s', 360) * 1000).unref();
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', PORT, '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 80 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
}
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36';
const ctxOpts = { viewport: { width: 915, height: 412 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: UA };
if (args.includes('--video')) ctxOpts.recordVideo = { dir: OUT, size: { width: 915, height: 412 } };
const context = await browser.newContext(ctxOpts);
const page = await context.newPage();
const errs = [];
page.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
await page.goto(url, { waitUntil: 'load', timeout: 60000 });
await page.waitForFunction(() => window.gameHooks?.startMatch, null, { timeout: 60000 });
await page.evaluate(async ({ nom, glb }) => {
  const { PERSOS } = await import('/src/gameplay/catalogue/persos.ts');
  const boss = { id: 'boss-' + nom, name: nom, model: 'custom', glbUrl: glb, hpMax: 300, power: 8, agility: 3, trait: 'heavy', catchphrase: '' };
  window.gameHooks.startMatch({ fighters: [PERSOS[0], boss], vsAI: true, difficulty: 'medium', seed: 11 });
}, { nom, glb });
await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 60000 });
await page.waitForFunction(() => window.__fighters?.rigs?.[1]?.animator, null, { timeout: 60000 });

// ---- phases : on masque les groupes de visibilité par préfixe de nom (ce que le jeu fera : Rhonda_p1* en phase 1, Rhonda_p2* en phase 2)
// (copie de engine-check2.mjs + options --hide <préfixes,> et --hero-also ; l'outil des techniciens n'est pas modifié)
const hide = opt('--hide', 'Rhonda_p2').split(',').filter(Boolean);
await page.evaluate((hide) => {
  const r = window.__fighters.rigs[1];
  window.__setPhase = (pref) => { r.root.traverse((o) => { if (o.isMesh && !o.userData.isOutline) { const h = pref.some((p) => o.name.startsWith(p)); o.visible = !h; } }); };
  window.__setPhase(hide);
}, hide);
// --no-team-tint : simule le correctif moteur proposé (pas d'émissif de couleur d'équipe sur un boss,
// src/scene/fighters/loader.ts : `totalEmissiveRadiance += uTeamColor * 0.15` teinte tout le boss en bleu/violet)
if (args.includes('--no-team-tint')) {
  await page.evaluate(() => {
    window.__fighters.rigs[1].root.traverse((o) => {
      const m = o.material;
      if (!o.isMesh || o.userData.isOutline || !m?.onBeforeCompile) return;
      const prev = m.onBeforeCompile;
      m.onBeforeCompile = (s, r) => { prev(s, r); s.uniforms.uTeamColor.value.setRGB(0, 0, 0); };
      m.customProgramCacheKey = () => 'boss-no-team';
      m.needsUpdate = true;
    });
  });
}
const info = await page.evaluate(async (camMode) => {
  const F = window.__fighters, rig = F.rigs[1], a = rig.animator;
  const V3 = rig.container.position.constructor;
  const boxOf = (c) => { let bx = null; c.updateMatrixWorld(true); c.traverse((o) => { if (o.isSkinnedMesh && !o.userData.isOutline) { o.computeBoundingBox(); const b = o.boundingBox.clone().applyMatrix4(o.matrixWorld); bx = bx ? bx.union(b) : b; } }); return bx; };
  const box = boxOf(rig.container), myBox = boxOf(F.rigs[0].container);
  const bones = []; const morph = {};
  rig.root.traverse((o) => {
    if (o.isBone) bones.push(o.name);
    if (o.isMesh && o.morphTargetDictionary && !o.userData.isOutline) morph[o.name] = Object.keys(o.morphTargetDictionary);
  });
  const H = box.max.y - box.min.y;
  window.__bossH = H;
  const ctx = window.ctx, T = ctx.three;
  const head = rig.root.getObjectByName('head');
  const v = new V3();
  window.__camMode = camMode;
  ctx.loop.addSystem('bossCam2', () => {
    const me = ctx.state.players[0].pos, foe = ctx.state.players[1].pos;
    rig.root.getWorldDirection(v);          // +Z du modèle = devant du boss : on filme depuis SON devant
    const dl = Math.hypot(v.x, v.z) || 1;
    const H = window.__bossH, ux = -v.x / dl, uz = -v.z / dl;
    const mode = window.__camMode;
    if (mode === 'rtview') { window.__rt(); return; }
    if (window.__fov0 && T.cameras[0].fov !== window.__fov0) { T.cameras[0].fov = window.__fov0; T.cameras[0].updateProjectionMatrix(); }
    if (mode === 'face' && head) {
      head.getWorldPosition(v);
      // l'os head est à la base du crâne : on vise un peu au-dessus
      T.cameras[0].position.set(v.x - ux * H * 0.8 - uz * H * 0.08, v.y + H * 0.14, v.z - uz * H * 0.8 + ux * H * 0.08);
      T.cameras[0].lookAt(v.x, v.y + H * 0.13, v.z);
    } else if (mode === 'side') {
      T.cameras[0].position.set(foe[0] - uz * H * 2.0 - ux * H * 0.4, foe[1] + H * 1.25, foe[2] + ux * H * 2.0 - uz * H * 0.4);
      T.cameras[0].lookAt(foe[0], foe[1] + H * 0.5, foe[2]);
    } else {
      T.cameras[0].position.set(foe[0] - ux * H * 2.0 - uz * H * 0.5, foe[1] + H * 0.7, foe[2] - uz * H * 2.0 + ux * H * 0.5);
      T.cameras[0].lookAt(foe[0], foe[1] + H * 0.5, foe[2]);
    }
  }, 900);
  const clipNames = [...a.actions.keys()];
  return { height: +H.toFixed(3), playerHeight: +(myBox.max.y - myBox.min.y).toFixed(3), bones: bones.length, extraBones: bones.filter((n) => /^(sec_|face_|acc_)/.test(n)),
    morph, clips: clipNames, bossScaleExtra: rig.root.getObjectByProperty('type', 'Bone')?.parent?.userData ?? null };
}, camMode);
console.log('boss : hauteur', info.height, 'm (joueur', info.playerHeight, ') ·', info.bones, 'os dont', info.extraBones.length, 'extras · clips', info.clips.length, '· morph', JSON.stringify(info.morph));

// ---- temps gelé dès le début (aucun tir, aucun effet : image propre), puis balayage des clips
await page.evaluate((fx) => { window.__fast = 1e-6; window.__faceExtra = fx; }, opt('--face-extra', null));
// ---- vue du JEU sur téléphone (RTVIEW de la planche concept : 45° vertical, 6,5 m derrière le héros, 3,6 m au-dessus,
// 2 m à droite) avec le héros à 7,5 m puis 13 m du boss : mesure la hauteur du boss en pixels CSS (cible 60-110 px)
if (args.includes('--rtview')) {
  await page.waitForTimeout(2600);   // le « GO! » de départ masque le boss
  const rtv = [];
  for (const d of opt('--rtview-d', '6,13').split(',').map(Number)) {
    const px = await page.evaluate((d) => {
      const T = window.ctx.three, cam = T.cameras[0], rig = window.__fighters.rigs[1];
      const V3 = rig.container.position.constructor;
      const foe = new V3(...window.ctx.state.players[1].pos), me = new V3(...window.ctx.state.players[0].pos);
      const dir = foe.clone().sub(me); dir.y = 0; dir.normalize();
      const right = new V3(-dir.z, 0, dir.x);
      window.__fov0 ??= cam.fov;
      window.__rt = () => {
        cam.fov = 45; cam.updateProjectionMatrix();
        cam.position.copy(foe).addScaledVector(dir, -(d + 6.5)).addScaledVector(right, 2).add(new V3(0, 3.6, 0));
        cam.lookAt(foe.x - dir.x * d * 0.35, foe.y + 0.6, foe.z - dir.z * d * 0.35);
        // le boss regarde le héros (comme en combat) : +Z du modèle vers le héros
        const c = rig.container; c.rotation.y = Math.atan2(-dir.x, -dir.z); c.updateMatrixWorld(true);
      };
      window.__camMode = 'rtview';
      rig.animator.play?.('idle', { loop: true, restart: true, fade: 0 });
      // hauteur à l'écran : boîte du boss projetée
      let bx = null; rig.container.updateMatrixWorld(true);
      rig.container.traverse((o) => { if (o.isSkinnedMesh && !o.userData.isOutline && o.visible) { o.computeBoundingBox(); const b = o.boundingBox.clone().applyMatrix4(o.matrixWorld); bx = bx ? bx.union(b) : b; } });
      return { lo: [bx.min.x, bx.min.y, bx.min.z], hi: [bx.max.x, bx.max.y, bx.max.z] };
    }, d);
    await page.waitForTimeout(400);
    const h = await page.evaluate(({ lo, hi }) => {
      const T = window.ctx.three, cam = T.cameras[0], V3 = window.__fighters.rigs[1].container.position.constructor;
      const c = new V3((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2), t = c.clone(); t.y = hi[1];
      c.project(cam); t.project(cam);
      return { h: Math.round(Math.abs(t.y - c.y) / 2 * innerHeight), x: Math.round((c.x + 1) / 2 * innerWidth),
        top: Math.round((1 - t.y) / 2 * innerHeight), bottom: Math.round((1 - c.y) / 2 * innerHeight) };
    }, px);
    const file = `rtview-${String(d).replace('.', '_')}m.png`;
    await page.screenshot({ path: `${OUT}/${file}` });
    rtv.push({ d, file, ...h });
    console.log(`vue du jeu, héros à ${d} m : boss ≈ ${h.h} px de haut (écran ${await page.evaluate(() => innerHeight)} px)`);
  }
  writeFileSync(`${OUT}/rtview.json`, JSON.stringify(rtv, null, 1));
  await page.evaluate((m) => { window.__camMode = m; }, camMode);
  if (args.includes('--rtview-only')) { await browser.close(); server?.kill(); process.exit(0); }
}
// ---- 2. clips forcés, temps gelé, balayage image par image
await page.waitForTimeout(300);
// l'objet tenu (sticker d'arme du moteur) masquerait le visage et la queue : on le cache pendant les balayages
await page.evaluate(() => { const r = window.__fighters.rigs[1]; for (const s of [r.handSlotR, r.handSlotL]) s?.children.forEach((c) => { c.visible = false; }); });
const sheets = [];
async function sweep(name, cam) {
  const ok = await page.evaluate(({ name, cam, base }) => {
    const a = window.__fighters.rigs[1].animator;
    if (!a.has(name)) return false;
    if (!a.__orig) { a.__orig = { play: a.play.bind(a), playUpper: a.playUpper.bind(a) }; a.play = () => {}; a.playUpper = () => {}; a.update = () => {}; /* le mixeur n écrit un os que si sa valeur change : sans cela la remise au repos de update() gagnerait */ }
    a.__orig.play(name, { loop: true, restart: true, fade: 0 });
    // temps du jeu gelé : un fondu ne progresse plus (poids 0 = pose de repos en T) -> on force le poids
    for (const [n, ac] of a.actions) { if (n === name) { ac.enabled = true; ac.stopFading(); ac.setEffectiveWeight(1); ac.play(); } else if (n === window.__faceExtra) { ac.enabled = true; ac.stopFading(); ac.setEffectiveWeight(1); ac.play(); } else { ac.stopFading(); ac.stop(); } }
    window.__camMode = cam || base;
    return true;
  }, { name, cam, base: camMode });
  if (!ok) { console.warn('clip absent du modèle :', name); return; }
  const dur = await page.evaluate((name) => window.__fighters.rigs[1].animator.duration(name), name);
  const files = [];
  const k = FRAMES;
  for (let i = 0; i < k; i++) {
    const t = (i / k) * dur;
    await page.evaluate(({ name, t }) => {
      const a = window.__fighters.rigs[1].animator;
      const act = a.actions.get(name);
      act.paused = false; act.time = t; act.timeScale = 1e-9;
      const fx = window.__faceExtra && a.actions.get(window.__faceExtra);   // clip « visage seul » joué EN PARALLÈLE du corps
      if (fx) { fx.paused = false; fx.time = (t * 0.7) % 1; fx.timeScale = 1e-9; }
      a.mixer.update(0);
    }, { name, t });
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.waitForTimeout(60);
    if (args.includes('--debug') && i === 3) {
      console.log('debug', name, JSON.stringify(await page.evaluate((name) => {
        const r = window.__fighters.rigs[1], a = r.animator, act = a.actions.get(name);
        const b = r.root.getObjectByName('upperarml');
        const tr = act.getClip().tracks.filter((t) => t.name.startsWith('upperarml')).map((t) => t.name + ':' + t.values.length + ':' + Array.from(t.values.slice(0, 4)).map((x) => +x.toFixed(3)));
        return { tr, q: b.quaternion.toArray().map((x) => +x.toFixed(3)), w: act.getEffectiveWeight(), ts: act.timeScale, time: act.time, running: act.isRunning(), enabled: act.enabled, mixerTime: a.mixer.time };
      }, name)));
    }
    const f = `${OUT}/${name}${cam ? '-' + cam : ''}-${String(i).padStart(2, '0')}.png`;
    await page.screenshot({ path: f });
    files.push(f);
  }
  sheets.push({ name: name + (cam ? '-' + cam : ''), files, dur });
}
for (const c of clips) { const [nm, cm] = c.split(":"); await sweep(nm, cm ?? null); }
if (args.includes('--face-clips') || camMode === 'face') { /* le mode de caméra vient de --cam */ }
// visage en gros plan : les mêmes clips d'expression
if (!args.includes('--no-face')) for (const c of (opt('--face-on', 'hit,cheer,boss_roar')).split(',')) await sweep(c, 'face');

// test direct des morph targets : chaque forme à 1, visage en gros plan (les clips sont arrêtés)
if (Object.keys(info.morph).length && !args.includes('--no-morph')) {
  const names = Object.values(info.morph)[0];
  const mfiles = []; const morphDisp = {};
  const shellInfo = await page.evaluate(() => { const r = window.__fighters.rigs[1]; const out = []; r.root.traverse((o) => { if (o.isMesh && o.morphTargetDictionary && !o.userData.isOutline) { for (const c of o.children) if (c.userData.isOutline) out.push({ mesh: o.name, shellSharesInfluences: c.morphTargetInfluences === o.morphTargetInfluences, shellHasInfluences: !!c.morphTargetInfluences }); } }); return out; });
  console.log('coques de contour et morph :', JSON.stringify(shellInfo));
  await page.evaluate(() => { const r = window.__fighters.rigs[1]; r.animator.mixer.stopAllAction(); window.__camMode = 'face'; });
  for (const nm of ['neutre', ...names]) {
    await page.evaluate(([nm, gain]) => { const r = window.__fighters.rigs[1]; r.root.traverse((o) => { if (o.isMesh && o.morphTargetDictionary && !o.userData.isOutline) { o.morphTargetInfluences.fill(0); if (nm !== 'neutre') o.morphTargetInfluences[o.morphTargetDictionary[nm]] = gain; } }); }, [nm, +opt("--morph-gain", 1)]);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.waitForTimeout(80);
    const f = `${OUT}/morph-${nm}.png`;
    await page.screenshot({ path: f });
    mfiles.push(f);
    morphDisp[nm] = await page.evaluate(() => { const r = window.__fighters.rigs[1]; let res = null; r.root.traverse((o) => { if (o.isSkinnedMesh && o.morphTargetDictionary && !o.userData.isOutline) { const V = r.container.position.constructor; const v = new V(); const arr = []; for (let i = 0; i < o.geometry.attributes.position.count; i++) { o.getVertexPosition(i, v); arr.push(v.x, v.y, v.z); } res = arr; } }); return res; });
  }
  sheets.push({ name: 'morph', files: mfiles, dur: 0 });
  // déplacement réel des sommets (skinning + morph appliqués par three) par rapport à « neutre »
  const base = morphDisp['neutre'];
  const summary = {};
  for (const nm of names) {
    const a = morphDisp[nm]; let mx = 0, moved = 0;
    for (let i = 0; i < a.length; i += 3) { const d = Math.hypot(a[i] - base[i], a[i + 1] - base[i + 1], a[i + 2] - base[i + 2]); if (d > mx) mx = d; if (d > 0.005) moved++; }
    summary[nm] = { maxMove: +mx.toFixed(3), movedVertices: moved };
  }
  console.log('morph : déplacement mesuré dans le moteur (m, avant échelle du perso) :', JSON.stringify(summary));
  info.morphMeasured = summary;
}
// mesure du mouvement des os extras sur 'idle' (temps balayé) : preuve que le secondaire bouge dans le moteur
const motion = await page.evaluate(() => {
  const rig = window.__fighters.rigs[1], a = rig.animator;
  const THREE = rig.root.position.constructor; // Vector3
  const extra = []; rig.root.traverse((o) => { if (o.isBone && /^(sec_|face_)/.test(o.name)) extra.push(o); });
  const name = a.has('run') ? 'run' : 'idle';
  for (const [n, ac] of a.actions) { if (n === name) { ac.enabled = true; ac.stopFading(); ac.setEffectiveWeight(1); ac.play(); ac.timeScale = 0; } else ac.stop(); }
  const act = a.actions.get(name); const dur = a.duration(name);
  const lo = {}, hi = {};
  const v = new THREE();
  for (let i = 0; i <= 12; i++) {
    act.time = (i / 12) * dur * 0.999; a.mixer.update(0); rig.root.updateMatrixWorld(true);
    for (const b of extra) { b.getWorldPosition(v); const p = [v.x, v.y, v.z]; lo[b.name] = lo[b.name] ? lo[b.name].map((x, k) => Math.min(x, p[k])) : p; hi[b.name] = hi[b.name] ? hi[b.name].map((x, k) => Math.max(x, p[k])) : p; }
  }
  const out = {};
  for (const b of extra) out[b.name] = +Math.hypot(hi[b.name][0] - lo[b.name][0], hi[b.name][1] - lo[b.name][1], hi[b.name][2] - lo[b.name][2]).toFixed(3);
  return { clip: name, worldTravelOfExtraBones: out };
});
const draw = await page.evaluate(() => { const i = window.ctx.three.renderer.info; return { calls: i.render.calls, triangles: i.render.triangles, geometries: i.memory.geometries, textures: i.memory.textures }; });
console.log('appels de dessin :', JSON.stringify(draw));
console.log('mouvement monde des os extras sur', motion.clip, ':', JSON.stringify(motion.worldTravelOfExtraBones));

// ---- 3. séquence vivante (IA du jeu) : on rend le temps et les vraies fonctions de lecture
await page.evaluate(() => { const a = window.__fighters.rigs[1].animator; if (a.__orig) { a.play = a.__orig.play; a.playUpper = a.__orig.playUpper; delete a.update; } for (const [, ac] of a.actions) { ac.timeScale = 1; ac.stop(); } a.play('idle', { restart: true, fade: 0 }); window.__fast = 1; window.__camMode = 'body'; });
// ---- 1. séquence vivante (IA du jeu) : captures rapprochées
const live = [];
async function liveSequence() {
let n = 0;
const shot = async (prefix) => { await page.screenshot({ path: `${OUT}/${prefix}-${String(n++).padStart(2, '0')}.png` }); };
// (live est déclaré plus haut)
for (let i = 0; i < 6; i++) {   // approche et attaques de l'IA
  await page.waitForTimeout(450);
  live.push(await page.evaluate(() => window.__fighters.rigs[1].animator.current));
  await shot('live');
}
for (let i = 0; i < 3; i++) {   // coups reçus : vrai événement `hit`
  await page.evaluate((i) => window.__fighters.fakeHit(1, i % 2 === 0, 3), i);
  await page.waitForTimeout(160);
  live.push(await page.evaluate(() => window.__fighters.rigs[1].animator.current));
  await shot('live');
  await page.waitForTimeout(260);
  await shot('live');
}
console.log('clips vus en direct :', live.join(' > '));
}

await liveSequence();

// ---- planches de contact (un clip = une planche, 4 colonnes)
const sp = await context.newPage();
for (const s of sheets) {
  const cols = 4, rows = Math.ceil(s.files.length / cols);
  const imgs = s.files.map((f) => `<img src="data:image/png;base64,${readFileSync(f).toString('base64')}" style="width:25%;display:block;float:left">`).join('');
  await sp.setViewportSize({ width: 1830, height: rows * 206 });
  await sp.setContent(`<body style="margin:0;background:#222">${imgs}</body>`);
  await sp.waitForTimeout(250);
  await sp.screenshot({ path: `${OUT}/${s.name}-planche.png` });
}
writeFileSync(`${OUT}/mesures.json`, JSON.stringify({ ...info, live, motion, draw, errs: errs.slice(0, 10) }, null, 1));
console.log('erreurs console :', errs.length ? errs.slice(0, 5) : 'aucune');
await context.close();
if (args.includes('--video')) {
  const v = readdirSync(OUT).find((f) => f.endsWith('.webm'));
  if (v) renameSync(`${OUT}/${v}`, `${OUT}/video.webm`);
}
await browser.close();
server?.kill();
