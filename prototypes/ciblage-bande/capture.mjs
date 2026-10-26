// Capture du prototype #26 : contexte mobile paysage (tactile), joue ~20 s de chaque variante
// via window.proto, vérifie le déplacement/tir par de vrais événements tactiles (CDP),
// et sauve des captures dans prototypes/ciblage-bande/captures/.
// Usage : node prototypes/ciblage-bande/capture.mjs
import { chromium, devices } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync, rmSync } from 'node:fs';

const PORT = 5193;
const URL = `http://localhost:${PORT}/prototypes/ciblage-bande/`;
const OUT = 'prototypes/ciblage-bande/captures';
rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });

async function up() { try { return (await fetch(URL)).ok; } catch { return false; } }
let server;
if (!(await up())) {
  server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', String(PORT), '--strictPort'], { stdio: 'ignore' });
  for (let i = 0; i < 60 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
  if (!(await up())) throw new Error('Vite ne répond pas');
}

const device = devices['Pixel 7'];
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const ctx = await browser.newContext({ ...device, viewport: { width: 932, height: 430 }, isMobile: true, hasTouch: true });
const page = await ctx.newPage();
const erreurs = [];
page.on('console', (m) => m.type() === 'error' && erreurs.push(m.text()));
page.on('pageerror', (e) => erreurs.push(e.message));

const proto = (expr) => page.evaluate(expr);
async function shot(name) {
  const p = `${OUT}/${name}.png`;
  await page.screenshot({ path: p });
  console.log('capture', p);
}
// Oriente le stick vers le bot vivant le plus éloigné (pour provoquer un bascule de cible),
// ou vers le bot i-ème si `mode` = 'botI'.
async function stickToward(which) {
  await page.evaluate((w) => {
    const s = window.proto.state;
    const alive = s.bots.filter((b) => b.alive);
    if (!alive.length) return;
    let b = alive[0];
    if (w === 'far') b = alive.reduce((a, c) => (Math.hypot(c.x - s.playerPos[0], c.z - s.playerPos[2]) > Math.hypot(a.x - s.playerPos[0], a.z - s.playerPos[2]) ? c : a));
    else if (w === 'near') b = alive.reduce((a, c) => (Math.hypot(c.x - s.playerPos[0], c.z - s.playerPos[2]) < Math.hypot(a.x - s.playerPos[0], a.z - s.playerPos[2]) ? c : a));
    const dx = b.x - s.playerPos[0], dz = b.z - s.playerPos[2], l = Math.hypot(dx, dz) || 1;
    const fwd = [Math.sin(s.camYaw), Math.cos(s.camYaw)];
    const right = [-fwd[1], fwd[0]];
    window.proto.stick((dx / l) * right[0] + (dz / l) * right[1], (dx / l) * fwd[0] + (dz / l) * fwd[1]);
  }, which);
}
// Dirige le stick vers une direction monde (dx,dz), exprimée en repère caméra.
const stickWorld = (dx, dz) => page.evaluate(([x, z]) => {
  const s = window.proto.state;
  const l = Math.hypot(x, z) || 1;
  const fwd = [Math.sin(s.camYaw), Math.cos(s.camYaw)];
  const right = [-fwd[1], fwd[0]];
  window.proto.stick((x / l) * right[0] + (z / l) * right[1], (x / l) * fwd[0] + (z / l) * fwd[1]);
}, [dx, dz]);
async function getState() {
  return page.evaluate(() => {
    const s = window.proto.state;
    return { switches: s.switches, target: s.target?.name ?? null, player: s.playerPos, camYaw: s.camYaw, bots: s.bots, charging: s.charging };
  });
}
// (a) STRAFE : 10 s de stick plein côté par rapport à la cible verrouillée → cercle autour d'elle.
async function strafeScenario(v) {
  const s0 = await getState();
  for (let i = 0; i < 25; i++) {
    const s = await getState();
    const t = s.bots.find((b) => b.name === s.target) ?? s.bots[0];
    const dx = t.x - s.player[0], dz = t.z - s.player[2], l = Math.hypot(dx, dz) || 1;
    await stickWorld(-dz / l, dx / l);          // perpendiculaire : on tourne autour
    await page.waitForTimeout(400);
  }
  await page.evaluate(() => window.proto.stick(0, 0));
  const s1 = await getState();
  console.log(`  ${v} STRAFE: switches=${s1.switches - s0.switches} (cible ${s0.target} -> ${s1.target})`);
  return s1.switches - s0.switches;
}
// (b) RUN-TOWARD : 1,5 s de stick vers un bot PRÉCIS (pas la cible) → la cible doit devenir lui.
async function runTowardScenario(v) {
  const s0 = await getState();
  const candidates = s0.bots.filter((b) => b.alive && b.name !== s0.target);
  const goal = candidates[0];
  for (let i = 0; i < 8; i++) {
    const s = await getState();
    const g = s.bots.find((b) => b.name === goal.name);
    if (!g?.alive) break;
    await stickWorld(g.x - s.player[0], g.z - s.player[2]);
    await page.waitForTimeout(200);
  }
  await page.evaluate(() => window.proto.stick(0, 0));
  await page.waitForTimeout(300);
  const s1 = await getState();
  console.log(`  ${v} RUN-TOWARD: visé ${goal.name}, verrouillé ${s1.target} (switches=${s1.switches - s0.switches})`);
  return { goal: goal.name, locked: s1.target, switches: s1.switches - s0.switches };
}

try {
  await page.goto(`${URL}?v=A`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.proto?.state);
  await page.waitForTimeout(800);

  // ---- Test tactile réel (CDP, pas window.proto) --------------------------
  const cdp = await ctx.newCDPSession(page);
  const pos0 = await proto('window.proto.state.playerPos');
  // Drag du pouce gauche : joystick dans la zone gauche, balayage vers le haut-droite.
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 200, y: 320, id: 1 }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: 250, y: 260, id: 1 }] });
  await page.waitForTimeout(1200);
  const pos1 = await proto('window.proto.state.playerPos');
  const moved = Math.hypot(pos1[0] - pos0[0], pos1[2] - pos0[2]);
  // Appui maintenu sur FIRE (coin bas droit) puis relâcher.
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 200, y: 320, id: 1 }, { x: 855, y: 380, id: 2 }] });
  await page.waitForTimeout(600);
  const charge = await proto('window.proto.state.charge');
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await page.waitForTimeout(300);
  const shots = await proto('window.proto.state.shots');
  console.log(`TOUCH: déplacement ${moved.toFixed(2)} m, charge ${charge}, tirs ${shots}`);
  if (moved < 0.5) erreurs.push('le vrai drag tactile n\'a pas déplacé le joueur');
  if (charge <= 0) erreurs.push('le vrai appui FIRE n\'a pas chargé');
  if (shots < 1) erreurs.push('le vrai lâcher FIRE n\'a pas tiré');

  // ---- Tap-to-lock réel (CDP) + comportement STICKY vs OVERRIDABLE ----------
  async function cdpTap(x, y) {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, id: 9 }] });
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  }
  for (const mode of ['OVERRIDABLE', 'STICKY']) {
    await proto(`window.proto.setVariant('A')`);
    await proto(`window.proto.state.tapMode = '${mode}'`);
    await page.waitForTimeout(300);
    // Choisir un bot vivant non-cible dont le point écran est hors des boutons.
    const pick = await page.evaluate(() => {
      const s = window.proto.state;
      for (const b of s.bots) {
        if (b.name === s.target?.name || !b.alive) continue;
        const p = window.proto.botScreen(b.name);
        if (p && p[0] > 40 && p[0] < 830 && p[1] > 60 && p[1] < 330) return { name: b.name, p };
      }
      return null;
    });
    if (pick) {
      await cdpTap(Math.round(pick.p[0]), Math.round(pick.p[1]));
      await page.waitForTimeout(300);
      const locked = await proto('window.proto.state.target?.name');
      console.log(`  TAP ${mode}: touché ${pick.name} → verrouillé ${locked}`);
      if (locked !== pick.name) erreurs.push(`tap ${mode} : visé ${pick.name}, verrouillé ${locked}`);
    } else console.log(`  TAP ${mode}: aucun bot à l'écran dans une zone tappable (scénario sauté)`);

    // STICKY : courir vers un AUTRE bot ne doit PAS basculer ; OVERRIDABLE : ça bascule.
    const s0 = await getState();
    const other = s0.bots.find((b) => b.alive && b.name !== s0.target);
    for (let i = 0; i < 8 && other; i++) {
      const s = await getState();
      const g = s.bots.find((b) => b.name === other.name);
      if (!g?.alive) break;
      await stickWorld(g.x - s.player[0], g.z - s.player[2]);
      await page.waitForTimeout(190);
    }
    await proto('window.proto.stick(0, 0)');
    await page.waitForTimeout(300);
    const s1 = await getState();
    const expected = mode === 'STICKY' ? s0.target : other?.name;
    console.log(`  ${mode}: course vers ${other?.name} → verrouillé ${s1.target} (attendu ${expected})`);
    if (s1.target !== expected) erreurs.push(`${mode} : attendu ${expected}, obtenu ${s1.target}`);
  }

  // ---- Variantes : scénarios dirigés (strafe / run-toward) puis jeu scripté --
  for (const v of ['A', 'B']) {
    await proto(`window.proto.setVariant('${v}')`);
    await page.waitForTimeout(800);
    const strafe = await strafeScenario(v);
    const rt = await runTowardScenario(v);
    if (v === 'A' && strafe > 0) erreurs.push(`A strafe : ${strafe} bascule(s), attendu 0`);
    if (v === 'A' && rt.locked !== rt.goal) erreurs.push(`A run-toward : visé ${rt.goal}, verrouillé ${rt.locked}`);
    await shot(`${v}-1-lock`);
    // Courir vers le bot le plus proche pendant 4 s.
    for (let i = 0; i < 8; i++) { await stickToward('near'); await page.waitForTimeout(500); }
    // Tir chargé en plein vol : capture mi-charge.
    await proto('window.proto.fire(true)');
    await page.waitForTimeout(650);
    await shot(`${v}-2-charge`);
    await proto('window.proto.fire(false)');
    await page.waitForTimeout(400);
    // Provoquer un bascule : courir vers le bot le plus loin (les autres passent "devant").
    for (let i = 0; i < 10; i++) { await stickToward('far'); await page.waitForTimeout(400); }
    await shot(`${v}-3-switch`);
    // Quelques tirs puis fin de manche forcée pour la carte de fin.
    for (let i = 0; i < 3; i++) {
      await proto('window.proto.fire(true)');
      await page.waitForTimeout(1100);
      await proto('window.proto.fire(false)');
      await page.waitForTimeout(300);
    }
    await proto('window.proto.state.timeLeft = 1.5');
    await page.waitForTimeout(2200);
    await shot(`${v}-4-summary`);
    const s = await proto('JSON.stringify(window.proto.state)');
    console.log(`${v} stats:`, s);
  }
} finally {
  await browser.close();
  server?.kill();
}

console.log(erreurs.length ? `ERREURS: ${erreurs.join(' | ')}` : 'OK: zéro erreur console');
process.exit(erreurs.length ? 1 : 0);
