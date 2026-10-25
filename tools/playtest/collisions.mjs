// Reproduction déterministe des blocages de marche (lot arenes) et test du tremplin grille-pain.
// Sur chaque map : P1 marche dans les 4 directions et en diagonale depuis son apparition, puis depuis une
// grille de points qui couvre tout le plateau (pont du galion, îlot de la cuisine). On mesure le déplacement
// réel face à l'attendu (vitesse de marche x temps de jeu écoulé). Un pas « bloqué » sans obstacle devant ni
// vide devant est un blocage du sol. Dangers de map et mort subite coupés pendant la mesure.
// Usage : node tools/playtest/collisions.mjs [url] [--rapide] [--maps=galion,cuisine] (défaut http://localhost:5181/)
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { ouvrirPage, attendreJeu, dort, ROOT } from './lib.mjs';

const RAPIDE = process.argv.includes('--rapide'); // saute la marche sur la grille (le contrôleur seul la couvre)
const URL = process.argv.slice(2).find((a) => a.startsWith('http')) || 'http://localhost:5181/';
const AXE = 'collisions';
const DIRS = [
  ['up'], ['down'], ['left'], ['right'],
  ['up', 'left'], ['up', 'right'], ['down', 'left'], ['down', 'right'],
];
// Grilles (x, z) par map : tout le plateau à 2 m de pas, bords exclus (marge 1 m).
const GRILLES = {
  galion: { x: [-12, 13.5], z: [-4, 4], pas: 1.75 },
  cuisine: { x: [-12, 12], z: [-9.5, 9.5], pas: 2 },
  archipel: { x: [-11, 11], z: [-11, 11], pas: 2 },
};

const { browser, page } = await ouvrirPage(AXE, URL, { contexte: { viewport: { width: 960, height: 540 } } });
await attendreJeu(page);

// Outils dans la page : modules du jeu servis par Vite (même instance que le jeu).
await page.evaluate(async () => {
  // Même URL que le jeu (après un rechargement à chaud, Vite ajoute ?t=... : sinon, autre instance du module).
  window.__imp = (chemin) => {
    const e = performance.getEntriesByType('resource').map((r) => r.name).filter((n) => new URL(n).pathname === chemin).pop();
    return import(e || chemin);
  };
  const imp = window.__imp;
  const E = await imp('/src/scene/maps/engine.ts');
  const Rt = await imp('/src/gameplay/runtime.ts');
  const C = await imp('/src/gameplay/character.ts');
  const M = await imp('/src/gameplay/movement.ts');
  const T = await imp('/src/gameplay/tuning.ts');
  const ctx = window.ctx;
  window.__col = {
    E, Rt, C, M, T,
    demarrer(map) {
      T.RT.suddenDeathS = 1e9;
      window.gameHooks.setSeed(7);
      window.gameHooks.startMatch({ map, split: true, stocks: 9 });
    },
    couperDangers() { const d = E.currentMapDef(); if (d) d.periodicEvent.maxEvents = 0; },
    poser(p, pos) {
      C.teleport(ctx, p, pos);
      const rt = Rt.getRuntime().players[p];
      rt.grounded = true; rt.vy = 0; rt.hvel = [0, 0]; rt.launch = null; rt.edgePushS = 0; rt.hoverUntil = 0;
    },
    // Hauteur du sol solide sous (x, z) depuis 6 m : null si vide.
    solY(x, z) {
      const { RAPIER: R, world } = ctx.physics;
      const hit = world.castRay(new R.Ray({ x, y: 6, z }, { x: 0, y: -1, z: 0 }), 30, true, undefined, undefined, undefined, undefined,
        (c) => (c.parent()?.userData)?.kind !== 'player' && !c.isSensor() && !(c.parent()?.userData)?.oneWay);
      return hit ? 6 - hit.timeOfImpact : null;
    },
    // Direction monde voulue pour une combinaison de touches (même calcul que movement.ts).
    dirMonde(keys) {
      const mx = (keys.includes('right') ? 1 : 0) - (keys.includes('left') ? 1 : 0);
      const my = (keys.includes('up') ? 1 : 0) - (keys.includes('down') ? 1 : 0);
      const [fx, fz] = M.viewForward(ctx, 0);
      let wx = fx * my - fz * mx, wz = fz * my + fx * mx;
      const l = Math.hypot(wx, wz) || 1;
      return [wx / l, wz / l];
    },
    // Obstacle (hors joueurs, capteurs, plateformes) ou vide devant, sur `dist` m : un arrêt y est légitime.
    legitime(pos, dir, dist) {
      const { RAPIER: R, world } = ctx.physics;
      // Rayons à 3 hauteurs et 3 décalages latéraux (largeur de la capsule) : un flacon fin compte aussi.
      for (const h of [0.25, 0.9, 1.5]) for (const lat of [-0.38, 0, 0.38]) {
        const o = { x: pos[0] - dir[1] * lat, y: pos[1] + h, z: pos[2] + dir[0] * lat };
        const hit = world.castRay(new R.Ray(o, { x: dir[0], y: 0, z: dir[1] }), dist + 0.45, true,
          undefined, undefined, undefined, undefined, (c) => (c.parent()?.userData)?.kind !== 'player' && !c.isSensor() && !(c.parent()?.userData)?.oneWay);
        if (hit) return 'obstacle';
      }
      for (let d = 0.3; d <= dist + 0.4; d += 0.2) if (C.isVoidAt(ctx, [pos[0] + dir[0] * d, pos[1], pos[2] + dir[1] * d])) return 'bord';
      return null;
    },
    // Point jouable : sol plat (y ~ 0) sous le centre et à 0,55 m autour (pas dans un accessoire).
    libre(x, z) {
      for (const [ox, oz] of [[0, 0], [0.55, 0], [-0.55, 0], [0, 0.55], [0, -0.55], [0.4, 0.4], [-0.4, 0.4], [0.4, -0.4], [-0.4, -0.4]]) {
        const y = this.solY(x + ox, z + oz);
        if (y == null || Math.abs(y) > 0.05) return false;
      }
      for (const pr of E.currentMapDef().props) {
        if (pr.kind === 'launcher' && Math.hypot(x - pr.pos[0], z - pr.pos[2]) < (pr.triggerRadius ?? 1.2) + 1.8) return false;
      }
      return true;
    },
    // Contrôleur Rapier seul (mêmes réglages que character.ts), capsule libre posée pieds à `y` : déplacement
    // horizontal rendu pour un pas de `pas` m. Sans le jeu autour : la mesure isole la géométrie du sol.
    controleur(points, offsets, dirs, pas) {
      const { RAPIER: R, world } = ctx.physics;
      const HH = T.CHARACTER_HALF_HEIGHT, RAD = T.CHARACTER_RADIUS;
      const col = world.createCollider(R.ColliderDesc.capsule(HH, RAD).setSensor(true).setCollisionGroups(0));
      const cc = world.createCharacterController(0.04);
      cc.setMaxSlopeClimbAngle((60 * Math.PI) / 180);
      cc.setMinSlopeSlideAngle((40 * Math.PI) / 180);
      cc.enableAutostep(0.35, 0.2, true);
      cc.enableSnapToGround(0.3);
      cc.setSlideEnabled(true);
      const filtre = (c) => c.handle !== col.handle && (c.parent()?.userData)?.kind !== 'player' && !(c.parent()?.userData)?.oneWay && !c.isSensor();
      const out = [];
      for (const [x, z, y0 = 0] of points) for (const dy of offsets) for (const [dx, dz] of dirs) {
        col.setTranslation({ x, y: y0 + dy + HH + RAD, z });
        cc.computeColliderMovement(col, { x: dx * pas, y: 0, z: dz * pas }, undefined, undefined, filtre);
        const m = cc.computedMovement();
        const h = Math.hypot(m.x, m.z);
        out.push({ x, z, dy, dir: [dx, dz], ratio: +(h / pas).toFixed(3), my: +m.y.toFixed(3) });
      }
      world.removeCharacterController(cc);
      world.removeCollider(col, false);
      return out;
    },
    // Galion : fait gîter le collider du pont (comme la vague) ; 0 = à plat.
    gite(rad) {
      let deck = null;
      // Corps fixe du pont : posé en (0,8 ; 0 ; 0) (galion.ts, DECK_SHIFT).
      ctx.physics.world.forEachRigidBody((b) => { const t = b.translation(); if (b.isFixed() && Math.abs(t.x - 0.8) < 1e-3 && Math.abs(t.y) < 1e-3 && Math.abs(t.z) < 1e-3) deck = b; });
      if (!deck) return false;
      const s = Math.sin(rad / 2), co = Math.cos(rad / 2);
      deck.setRotation({ x: s, y: 0, z: 0, w: co }, true);
      return true;
    },
    lire() {
      const p = ctx.state.players[0];
      return { pos: [...p.pos], t: ctx.loop.time, phase: ctx.state.phase, launch: !!Rt.getRuntime().players[0].launch };
    },
  };
});

async function attendrePhaseFight() {
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 });
  await dort(300);
  await page.evaluate(() => window.__col.couperDangers());
}

async function demarrer(map) {
  await page.evaluate((m) => window.__col.demarrer(m), map);
  await attendrePhaseFight();
}

// Un essai : P1 posé en `pos` (null = où il est), touches tenues `ms` ms, mesure.
async function essai(pos, keys, ms) {
  if ((await page.evaluate(() => window.ctx.state.phase)) !== 'fight') return null;
  if (pos) { await page.evaluate((p) => window.__col.poser(0, p), pos); await dort(120); }
  const a = await page.evaluate(() => window.__col.lire());
  const dir = await page.evaluate((k) => window.__col.dirMonde(k), keys);
  for (const k of keys) await page.evaluate((k2) => window.gameHooks.input(0, k2, true), k);
  const tFin = Date.now() + ms;
  let prev = a, chemin = 0;
  while (Date.now() < tFin) {
    await dort(40);
    const s = await page.evaluate(() => window.__col.lire());
    chemin += Math.hypot(s.pos[0] - prev.pos[0], s.pos[2] - prev.pos[2]);
    prev = s;
  }
  const b = prev;
  for (const k of keys) await page.evaluate((k2) => window.gameHooks.input(0, k2, false), k);
  await dort(60);
  const vitesse = await page.evaluate(() => window.__col.T.RT.moveSpeed);
  const dt = b.t - a.t;
  const dist = chemin; // longueur du chemin (la vue tourne autour de l'adversaire : trajet courbe)
  const attendu = vitesse * Math.max(0, dt - 1 / 60);
  const ratio = attendu > 0 ? dist / attendu : 0;
  let cause = null;
  if (ratio < 0.5) cause = await page.evaluate(([p, d, l]) => window.__col.legitime(p, d, l), [a.pos, dir, Math.max(0.3, attendu)]);
  return { depart: a.pos.map((v) => +v.toFixed(3)), touches: keys.join('+'), dist: +dist.toFixed(3), attendu: +attendu.toFixed(3), ratio: +ratio.toFixed(2), bloque: ratio < 0.5 && !cause, cause };
}

const resultats = { url: URL, maps: {}, tremplin: null };

const MAPS = (process.argv.find((a) => a.startsWith('--maps='))?.slice(7) || 'galion,cuisine,archipel').split(',');
for (const map of MAPS) {
  await demarrer(map);
  const spawn = await page.evaluate(() => window.ctx.state.players[0].pos.slice());
  const r = { spawn: { essais: [] }, surface: { essais: [], points: 0 } };
  // 1. Depuis le point d'apparition, chaque direction (on revient au point à chaque essai).
  for (const keys of DIRS) {
    const e = await essai(spawn, keys, 600);
    if (e) r.spawn.essais.push(e);
  }
  // 2. Toute la surface.
  const g = RAPIDE ? null : GRILLES[map];
  if (g) {
    const p2 = await page.evaluate(() => window.ctx.state.players[1].pos.slice());
    for (let x = g.x[0]; x <= g.x[1] + 1e-6; x += g.pas) {
      for (let z = g.z[0]; z <= g.z[1] + 1e-6; z += g.pas) {
        if (Math.hypot(x - p2[0], z - p2[2]) < 3) continue; // l'adversaire est un obstacle légitime
        if (!(await page.evaluate(([px, pz]) => window.__col.libre(px, pz), [x, z]))) continue; // vide, accessoire, tremplin
        const y = await page.evaluate(([px, pz]) => window.__col.solY(px, pz), [x, z]);
        // Le match peut se finir (temps) : on relance.
        if ((await page.evaluate(() => window.ctx.state.phase)) !== 'fight') await demarrer(map);
        r.surface.points++;
        for (const keys of DIRS) {
          const e = await essai([x, y + 0.0, z], keys, 260);
          if (e) r.surface.essais.push(e);
        }
      }
    }
  }
  // 3. Contrôleur seul, grille fine (0,5 m) sur tout le plateau, pieds de -1 à +6 cm du dessus.
  {
    const pts = await page.evaluate(() => {
      const out = [];
      for (let x = -14; x <= 15; x += 0.5) for (let z = -11; z <= 11; z += 0.5) if (window.__col.libre(x, z)) out.push([x, z]);
      return out;
    });
    const d8 = DIRS.map((_, i) => [Math.cos((i * Math.PI) / 4), Math.sin((i * Math.PI) / 4)]);
    const offs = [-0.2, -0.1, -0.05, -0.02, -0.01, 0, 0.005, 0.01, 0.02, 0.03, 0.04, 0.06];
    const res = await page.evaluate(([p, o, d]) => window.__col.controleur(p, o, d, 0.11), [pts, offs, d8]);
    const parOffset = {};
    for (const dy of offs) {
      const l = res.filter((e) => e.dy === dy);
      parOffset[dy] = { essais: l.length, bloques: l.filter((e) => e.ratio < 0.5).length, freines: l.filter((e) => e.ratio >= 0.5 && e.ratio < 0.9).length };
    }
    r.controleur = { points: pts.length, parOffset, exemples: res.filter((e) => e.ratio < 0.5 && e.dy >= 0 && e.dy <= 0.04).slice(0, 10) };
    console.log(`${map} · contrôleur seul (${pts.length} points x 8 directions) : ${JSON.stringify(parOffset)}`);
    for (const e of r.controleur.exemples.slice(0, 6)) console.log(`   BLOQUE en ${e.x}, ${e.z} pieds +${e.dy} vers ${e.dir.map((v) => v.toFixed(2))} : x${e.ratio}`);
    // Galion : même mesure, pont en gîte (6° et 12°, comme la vague).
    if (map === 'galion') {
      r.gite = {};
      for (const deg of [6, 12]) {
        const ok = await page.evaluate((d) => window.__col.gite((d * Math.PI) / 180), deg);
        await dort(300); // le pas physique suivant met à jour les requêtes
        const ptsY = await page.evaluate((p) => p.map(([x, z]) => [x, z, window.__col.solY(x, z)]).filter((q) => q[2] != null), pts);
        const resG = await page.evaluate(([p, o, d]) => window.__col.controleur(p, o, d, 0.11), [ptsY, [-0.05, -0.02, 0, 0.02, 0.04], d8]);
        await page.evaluate(() => window.__col.gite(0));
        await dort(200);
        r.gite[deg] = { pontTrouve: ok, essais: resG.length, bloques: resG.filter((e) => e.ratio < 0.5 && e.dy >= 0).length, bloquesEnfonce: resG.filter((e) => e.ratio < 0.5 && e.dy < 0).length, exemples: resG.filter((e) => e.ratio < 0.5).slice(0, 5) };
        console.log(`galion · gîte ${deg}° : ${JSON.stringify({ ...r.gite[deg], exemples: undefined })}`);
        for (const e of r.gite[deg].exemples.slice(0, 3)) console.log(`   BLOQUE en ${e.x}, ${e.z} pieds ${e.dy} vers ${e.dir.map((v) => v.toFixed(2))} : x${e.ratio}`);
      }
    }
  }
  // 4. Après une petite éjection (coup reçu) : on doit remarcher (le « galion bloqué » de RTFIX).
  {
    r.apresEjection = [];
    const departs = [spawn, [0, 0.05, -1.5], [3, 0.05, 1.5], [-3, 0.05, -2.5]];
    for (const dep of departs) {
      for (const [vx, vz] of [[0, 1], [1, 0], [-1, 0], [0, -1]]) {
        if ((await page.evaluate(() => window.ctx.state.phase)) !== 'fight') await demarrer(map);
        if (!(await page.evaluate(([x, z]) => window.__col.libre(x, z), [dep[0], dep[2]]))) continue;
        await page.evaluate(async ([p, v]) => {
          window.__col.poser(0, p);
          const { startLaunch } = await window.__imp('/src/gameplay/launch.ts');
          const { launchVector } = await window.__imp('/src/gameplay/formulas.ts');
          startLaunch(window.ctx, 0, launchVector([v[0], 0, v[1]], 4), 1);
        }, [dep, [vx, vz]]);
        await page.waitForFunction(() => !window.__col.lire().launch, null, { timeout: 10000 });
        await dort(250);
        for (const keys of [['left'], ['right'], ['up'], ['down']]) {
          const e = await essai(null, keys, 400);
          if (e) r.apresEjection.push({ ...e, ejection: [vx, vz] });
        }
      }
    }
  }
  const resume = (l) => ({ essais: l.length, bloques: l.filter((e) => e.bloque).length, arretsLegitimes: l.filter((e) => e.cause).length, ratioMin: l.length ? Math.min(...l.filter((e) => !e.cause).map((e) => e.ratio)) : null });
  r.spawn.resume = resume(r.spawn.essais);
  r.surface.resume = resume(r.surface.essais);
  r.apresEjectionResume = resume(r.apresEjection);
  resultats.maps[map] = r;
  console.log(`${map} · après une petite éjection : ${JSON.stringify(r.apresEjectionResume)}`);
  for (const e of r.apresEjection.filter((x) => x.bloque).slice(0, 8)) console.log(`   BLOQUE en ${e.depart.join(', ')} vers ${e.touches} : ${e.dist} m / ${e.attendu} m`);
  console.log(`${map} · apparition : ${JSON.stringify(r.spawn.resume)}`);
  for (const e of r.spawn.essais) console.log(`   ${e.touches.padEnd(11)} ${e.dist.toFixed(2)} m / ${e.attendu.toFixed(2)} m attendu (x${e.ratio})${e.bloque ? '  BLOQUE' : e.cause ? '  ' + e.cause : ''}`);
  if (g) {
    console.log(`${map} · surface (${r.surface.points} points) : ${JSON.stringify(r.surface.resume)}`);
    for (const e of r.surface.essais.filter((x) => x.bloque).slice(0, 25)) console.log(`   BLOQUE en ${e.depart.join(', ')} vers ${e.touches} : ${e.dist} m / ${e.attendu} m`);
  }
}

// 5. Tremplin grille-pain (cuisine) : 4 déclenchements (cibles tour à tour : planche droite, centre).
{
  await demarrer('cuisine');
  const essais = [];
  const cibles = await page.evaluate(() => window.__col.E.currentMapDef().props.find((p) => p.id === 'toaster').launchTargets);
  const planche = await page.evaluate(() => window.__col.E.currentMapDef().platforms.find((p) => p.id === 'board_right'));
  // Devant puis derrière le grille-pain (seuls côtés dans son rayon de contact), chaque cible.
  const departs = [[-10, 0.05, 6.6], [-10, 0.05, 6.6], [-10, 0.05, 3.85], [-10, 0.05, 3.85]];
  for (let i = 0; i < departs.length; i++) {
    await page.evaluate((p) => window.__col.poser(0, p), departs[i]);
    let lance = false;
    const t0 = Date.now();
    while (Date.now() - t0 < 6000) {
      const s = await page.evaluate(() => window.__col.lire());
      if (s.launch) lance = true;
      if (lance && !s.launch) break;
      await dort(50);
    }
    await dort(400);
    const fin = await page.evaluate(() => window.__col.lire());
    const cible = cibles[i % cibles.length];
    const surPlanche = Math.abs(fin.pos[0] - planche.top[0]) <= planche.halfX && Math.abs(fin.pos[2] - planche.top[2]) <= planche.halfZ && Math.abs(fin.pos[1] - planche.top[1]) < 0.15;
    const ecart = Math.hypot(fin.pos[0] - cible[0], fin.pos[2] - cible[2]);
    essais.push({ depart: departs[i], cible, arrivee: fin.pos.map((v) => +v.toFixed(2)), ecartXZ: +ecart.toFixed(2), lance, surPlanche: i % 2 === 0 ? surPlanche : undefined });
    await dort(2500); // recharge du tremplin
  }
  resultats.tremplin = essais;
  console.log(`tremplin : ${JSON.stringify(essais)}`);
}

const dir = join(ROOT, 'reports', 'playtest', AXE);
mkdirSync(dir, { recursive: true });
writeFileSync(join(dir, 'resume.json'), JSON.stringify(resultats, null, 2));
await browser.close();
const blocCtrl = (m) => Object.entries(m.controleur.parOffset).filter(([dy]) => +dy >= 0 && +dy <= 0.04).reduce((n, [, v]) => n + v.bloques, 0)
  + Object.values(m.gite ?? {}).reduce((n, v) => n + v.bloques, 0);
const parMap = Object.fromEntries(Object.entries(resultats.maps).map(([id, m]) => [id, m.spawn.resume.bloques + m.surface.resume.bloques + m.apresEjectionResume.bloques + blocCtrl(m)]));
const total = Object.values(parMap).reduce((n, v) => n + v, 0);
console.log(`blocages par map : ${JSON.stringify(parMap)}`);
// Le tremplin atteint sa plateforme à chaque fois, et chaque vol finit à moins de 0,6 m de sa cible.
const tremplinOk = resultats.tremplin.every((e, i) => e.lance && e.ecartXZ < 0.6 && (i % 2 !== 0 || e.surPlanche));
console.log(`BILAN : ${total} blocage(s), tremplin ${tremplinOk ? 'atteint sa plateforme' : "n'atteint PAS sa plateforme"}`);
process.exit(total === 0 && tremplinOk ? 0 : 1);
