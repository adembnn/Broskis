// Fond « bande » : une vraie scène du jeu (HUD masqué par CSS injecté, code du jeu intact) où le bot
// est rendu à trois endroits. La boucle est mise en pause, le conteneur du bot déplacé puis la scène
// redessinée à la main ; les trois rendus sont fusionnés par différence avec un rendu sans bot.
// Sort aussi un fond « boss » (bot agrandi) et un fond « ramassage » (bot couché, K.O.).
// Sans IA (vsAI: false) : aucun appel au stratège réseau du bot.
// Lancer depuis la racine : node reports/maquettes-hud/outil/fond-bande.mjs tout (serveur de dev sur 5173).
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';

const DIR = join(import.meta.dirname, '..');
const UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36';
const dort = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const context = await browser.newContext({ viewport: { width: 915, height: 412 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: UA });
const page = await context.newPage();
await page.goto('http://localhost:5173/', { waitUntil: 'load', timeout: 120000 });
await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
await dort(800);
await page.evaluate(() => window.gameHooks.startMatch({ vsAI: false, split: false, map: 'archipel', seed: 42 }));
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
await dort(5500);
await page.addStyleTag({ content: '.hud-root, .touch-root, [class*="commentary"] { display: none !important; }' });

const info = await page.evaluate(() => {
  const c = window.ctx;
  c.loop.paused = true;
  const f = [];
  c.three.scene.traverse((o) => { if (o.name?.startsWith('fighter-')) f.push(o); });
  window.__f = f;
  const cam = c.three.camera;
  return { fighters: f.map((o) => ({ name: o.name, pos: o.position.toArray(), parent: o.parent?.name, scale: o.scale.toArray() })),
    p: c.state.players.map((p) => p.pos), cam: cam.position.toArray(), viewMode: c.three.viewMode };
});
console.log(JSON.stringify(info));

// Rendu d'une pose : (dx, dz) relatif à P1, échelle, rotation ; null = bot caché. Rend une data URL PNG.
const MODE = process.argv[2] || 'sonde';
async function rendre(pose) {
  await page.evaluate((pose) => {
    const c = window.ctx;
    const bot = window.__f.find((o) => o.name.endsWith('-p1'));
    if (!window.__orig) window.__orig = { p: bot.position.clone(), r: bot.rotation.clone(), s: bot.scale.clone() };
    const o = window.__orig;
    if (!pose) { bot.visible = false; }
    else {
      bot.visible = true;
      // repère caméra au sol : a = devant (loin de la caméra), r = à droite de l'écran
      const p1 = c.state.players[0].pos, cam = c.three.camera.position;
      let fx = p1[0] - cam.x, fz = p1[2] - cam.z; const n = Math.hypot(fx, fz); fx /= n; fz /= n;
      const rx = -fz, rz = fx;
      bot.position.set(p1[0] + fx * pose.a + rx * pose.r, o.p.y + (pose.dy || 0), p1[2] + fz * pose.a + rz * pose.r);
      // face caméra par défaut, plus un écart en degrés
      const face = Math.atan2(-fx, -fz) + ((pose.tourne || 0) * Math.PI) / 180;
      bot.rotation.set(pose.rx || 0, face, pose.rz || 0);
      bot.scale.copy(o.s).multiplyScalar(pose.k || 1);
    }
    bot.updateMatrixWorld(true);
    c.three.render();
  }, pose);
  await dort(120);
  return (await page.screenshot()).toString('base64');
}

// Projette en px CSS la tête (haut) et les pieds d'une pose, et le perso du joueur.
async function projeter(pose) {
  return page.evaluate((pose) => {
    const c = window.ctx, cam = c.three.camera, V = cam.position.constructor;
    const p1 = c.state.players[0].pos;
    let fx = p1[0] - cam.position.x, fz = p1[2] - cam.position.z; const n = Math.hypot(fx, fz); fx /= n; fz /= n;
    const x = p1[0] + fx * pose.a - fz * pose.r, z = p1[2] + fz * pose.a + fx * pose.r;
    const pr = (v) => { v.project(cam); return [Math.round((v.x + 1) / 2 * innerWidth), Math.round((1 - v.y) / 2 * innerHeight)]; };
    return { tete: pr(new V(x, 1.75 * (pose.k || 1), z)), pieds: pr(new V(x, 0, z)) };
  }, pose);
}
async function joueur() {
  return page.evaluate(() => {
    const c = window.ctx, cam = c.three.camera, V = cam.position.constructor, p = c.state.players[0].pos;
    const pr = (v) => { v.project(cam); return [Math.round((v.x + 1) / 2 * innerWidth), Math.round((1 - v.y) / 2 * innerHeight)]; };
    return { tete: pr(new V(p[0], 1.75, p[2])), pieds: pr(new V(p[0], 0, p[2])) };
  });
}

if (MODE === 'sonde') {
  const poses = [null, { a: 5, r: 0 }, { a: 7, r: 4 }, { a: 7, r: -4 }, { a: 11, r: 2 }];
  for (let i = 0; i < poses.length; i++) writeFileSync(join(DIR, 'captures', `sonde-${i}.png`), Buffer.from(await rendre(poses[i]), 'base64'));
} else {
  // Scènes : poses du bot, les plus lointaines d'abord
  const SCENES = {
    'fond-bande.png': [{ a: 9.5, r: 2.4, tourne: 25 }, { a: 6, r: 3.9, tourne: -55 }, { a: 3.6, r: -5, tourne: 40 }],
    'fond-boss.png': [{ a: 10.5, r: 3.6, k: 2.3, tourne: 10 }],
    'fond-ko.png': [{ a: 9.5, r: 2.4, tourne: 25 }, { a: 3.4, r: 2.4, rz: Math.PI / 2, dy: 0.3, tourne: 70 }],
    'fond-victoire.png': [{ a: 9.5, r: 3.4, rz: -Math.PI / 2, dy: 0.3, tourne: -30 }, { a: 5.5, r: -4.2, rz: Math.PI / 2, dy: 0.3, tourne: 40 }, { a: 3.4, r: 2.4, rz: Math.PI / 2, dy: 0.3, tourne: 70 }],
  };
  const geo = { joueur: await joueur() };
  const base = await rendre(null);
  for (const [sortie, POSES] of Object.entries(SCENES)) {
    const couches = [];
    geo[sortie] = [];
    for (const p of POSES) { couches.push(await rendre(p)); geo[sortie].push(await projeter(p)); }
    const png = await page.evaluate(async ({ base, couches }) => {
      const charge = (b64) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = 'data:image/png;base64,' + b64; });
      const B = await charge(base);
      const W = B.width, H = B.height;
      const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
      const g = cv.getContext('2d'); g.drawImage(B, 0, 0);
      const out = g.getImageData(0, 0, W, H); const bd = new Uint8ClampedArray(out.data);
      for (const c of couches) {
        const I = await charge(c); const t = document.createElement('canvas'); t.width = W; t.height = H;
        const tg = t.getContext('2d'); tg.drawImage(I, 0, 0); const d = tg.getImageData(0, 0, W, H).data;
        for (let k = 0; k < d.length; k += 4) {
          const e = Math.abs(d[k] - bd[k]) + Math.abs(d[k + 1] - bd[k + 1]) + Math.abs(d[k + 2] - bd[k + 2]);
          if (e > 24) { out.data[k] = d[k]; out.data[k + 1] = d[k + 1]; out.data[k + 2] = d[k + 2]; }
        }
      }
      g.putImageData(out, 0, 0);
      return cv.toDataURL('image/png').split(',')[1];
    }, { base, couches });
    writeFileSync(join(DIR, sortie), Buffer.from(png, 'base64'));
    console.log('écrit', sortie);
  }
  writeFileSync(join(DIR, 'captures', 'fonds-geo.json'), JSON.stringify(geo, null, 1));
  console.log(JSON.stringify(geo));
}
await browser.close();
