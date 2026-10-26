// Maquettes des types de bots (fiche #14) : une vraie scène du jeu (HUD masqué par CSS, code intact,
// boucle en pause), 3 bots KayKit chargés via les modules du serveur de dev + leurs armes réelles
// (WeaponModel du jeu), plus les télécopies au sol. Rend A.png, B.png, C.png + geo.json (positions
// projetées pour les étiquettes de la planche). Usage : node reports/maquettes-bots/outil/rendre.mjs
// (serveur de dev sur :5173 — npm run dev).
import { chromium } from 'playwright';
import { writeFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

const DIR = join(import.meta.dirname, '..');
mkdirSync(DIR, { recursive: true });
const UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36';
const dort = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const context = await browser.newContext({ viewport: { width: 915, height: 412 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: UA });
const page = await context.newPage();
page.on('pageerror', (e) => console.error('pageerror', String(e).slice(0, 300)));
page.on('console', (m) => { if (m.type() === 'error') console.error('console', m.text().slice(0, 200)); });
await page.goto('http://localhost:5173/', { waitUntil: 'load', timeout: 120000 });
await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
await dort(800);
await page.evaluate(() => window.gameHooks.startMatch({ vsAI: false, split: false, map: 'archipel', seed: 42 }));
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
await dort(4000);
await page.addStyleTag({ content: '.hud-root, .touch-root, [class*="commentary"] { display: none !important; }' });

// Installe dans la page : persos chargés, armes du jeu, décals de télécopie. Appelé une fois.
await page.evaluate(async () => {
  const c = window.ctx;
  c.loop.paused = true;
  const L = await import('/src/scene/fighters/loader.ts');
  const V = await import('/src/scene/weapons/visual.ts');
  const { ARMES } = await import('/src/gameplay/catalogue/index.ts');
  const scene = c.three.scene;
  // THREE (même graphe de modules que le jeu via le serveur de dev ; les chemins varient selon le pré-bundle).
  let T = null;
  for (const u of ['/node_modules/three/build/three.module.js', '/node_modules/.vite/deps/three.js']) {
    try { T = await import(u); if (T?.Vector3) break; } catch {}
  }
  if (!T) {
    // Secours : construit un mini-THREE depuis les objets existants (jamais utilisé en pratique).
    throw new Error('module three introuvable');
  }
  window.__T = T;
  // Tous les combattants du jeu sont cachés SAUF le joueur (fighter-p0) : aucun bot parasite dans les rendus.
  let bot = null;
  scene.traverse((o) => {
    if (o.name?.startsWith('fighter-')) {
      if (!o.name.endsWith('-p0')) o.visible = false;
      else bot = o;
    }
  });
  const baseScale = bot ? bot.scale.x : 1;

  const M = {};
  for (const m of ['barbarian', 'mage', 'knight']) {
    const inst = await L.instantiateFighterModel({ model: m }, 1);
    M[m] = inst;
  }
  // Une instance par bot (instantiateFighterModel clone le squelette à chaque appel).
  for (const t of ['charger', 'shooter', 'heavy']) {
    const inst = await L.instantiateFighterModel({ model: 'rogue_hooded' }, 1);
    M[`rogue_${t}`] = inst;
    const instK = await L.instantiateFighterModel({ model: 'knight' }, 1);
    M[`knight_${t}`] = instK;
  }
  const arme = (id) => {
    const w = ARMES.find((a) => a.id === id);
    const mdl = V.takeWeaponModel(w);
    return mdl.root;
  };
  window.__W = { charger: arme('preset-banana'), shooter: arme('preset-stapler'), heavy: arme('preset-frying-pan') };

  // Attache l'arme à la main droite si le slot existe, sinon au-dessus/devant.
  const attache = (perso, armeRoot, { k = 1, haut = false, devant = false } = {}) => {
    const slot = perso.getObjectByName('handslotr') ?? perso.getObjectByName('handslot.r') ?? perso.getObjectByName('handslotl') ?? perso.getObjectByName('handslot.l');
    armeRoot.scale.setScalar(k);
    if (slot) {
      slot.add(armeRoot);
      armeRoot.position.set(0, haut ? 0.3 : 0, devant ? 0.25 : 0);
    } else {
      perso.add(armeRoot);
      armeRoot.position.set(0.35, haut ? 1.9 : 1.0, 0.25);
      armeRoot.scale.setScalar(k / baseScale);
    }
    return armeRoot;
  };

  // Pastille de couleur + picto, style sticker e1 (encre épaisse + marge vinyle).
  const stickerCv = (kind) => {
    const cv = document.createElement('canvas'); cv.width = cv.height = 256;
    const g = cv.getContext('2d');
    const encre = '#2B1D14', vinyle = '#F0E9DC';
    g.beginPath(); g.arc(128, 128, 112, 0, 7); g.fillStyle = encre; g.fill();
    g.beginPath(); g.arc(128, 128, 96, 0, 7); g.fillStyle = vinyle; g.fill();
    g.beginPath(); g.arc(128, 128, 82, 0, 7); g.fillStyle = { charger: '#E8742A', shooter: '#E0452B', heavy: '#2F7DE1' }[kind]; g.fill();
    g.strokeStyle = encre; g.fillStyle = encre; g.lineWidth = 14; g.lineCap = 'round'; g.lineJoin = 'round';
    if (kind === 'charger') {
      g.beginPath(); g.moveTo(72, 58); g.lineTo(140, 128); g.lineTo(72, 198); g.lineTo(104, 128); g.closePath(); g.fill();
      g.beginPath(); g.moveTo(140, 58); g.lineTo(208, 128); g.lineTo(140, 198); g.lineTo(172, 128); g.closePath(); g.fill();
    } else if (kind === 'shooter') {
      g.lineWidth = 12;
      g.beginPath(); g.arc(128, 128, 46, 0, 7); g.stroke();
      g.beginPath(); g.arc(128, 128, 10, 0, 7); g.fill();
      for (const [x1, y1, x2, y2] of [[128, 62, 128, 92], [128, 164, 128, 194], [62, 128, 92, 128], [164, 128, 194, 128]]) {
        g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
      }
    } else {
      g.beginPath(); g.moveTo(128, 62); g.lineTo(182, 84); g.lineTo(176, 150);
      g.quadraticCurveTo(160, 186, 128, 202); g.quadraticCurveTo(96, 186, 80, 150); g.lineTo(74, 84); g.closePath(); g.fill();
    }
    return cv;
  };

  const spriteCanvas = (cv, taille) => {
    const T = window.__T;
    const tex = new T.CanvasTexture(cv);
    tex.colorSpace = T.SRGBColorSpace;
    const m = new T.Sprite(new T.SpriteMaterial({ map: tex, depthTest: true }));
    m.scale.setScalar(taille);
    return m;
  };

  // Décals télécopie partagés par les 3 variantes.
  const chevrons = () => {
    const T = window.__T;
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128;
    const g = cv.getContext('2d');
    g.strokeStyle = '#E8742A'; g.lineWidth = 18; g.lineCap = 'round'; g.lineJoin = 'round';
    for (let i = 0; i < 3; i++) {
      const x = 70 + i * 150;
      g.beginPath(); g.moveTo(x, 18); g.lineTo(x + 90, 64); g.lineTo(x, 110); g.stroke();
    }
    const tex = new T.CanvasTexture(cv);
    tex.colorSpace = T.SRGBColorSpace;
    const m = new T.Mesh(new T.PlaneGeometry(3.2, 0.8),
      new T.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.y = 0.04; m.renderOrder = 5;
    return m;
  };
  const ligneVisee = () => {
    const T = window.__T;
    const m = new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 1, 6),
      new T.MeshBasicMaterial({ color: '#E0452B', transparent: true, opacity: 0.95, depthWrite: false }));
    m.renderOrder = 6;
    return m;
  };
  const anneau = () => {
    const T = window.__T;
    const m = new T.Mesh(new T.RingGeometry(0.85, 1.05, 48),
      new T.MeshBasicMaterial({ color: '#F0E9DC', transparent: true, opacity: 0.55, depthWrite: false, side: T.DoubleSide }));
    m.rotation.x = -Math.PI / 2; m.position.y = 0.03; m.renderOrder = 5;
    return m;
  };

  window.__B = { M, baseScale, attache, chevrons, ligneVisee, anneau, stickerCv, spriteCanvas };
});

const POS = {
  shooter: { a: 10, r: 5 },
  heavy: { a: 6.5, r: 1.5 },
  charger: { a: 3.9, r: -3.9 },
};

const geo = {};
for (const VARIANTE of ['A', 'B', 'C']) {
  await page.evaluate(async ({ VARIANTE, POS }) => {
    const c = window.ctx, B = window.__B, T = window.__T;
    const scene = c.three.scene;
    if (window.__bots) { for (const o of window.__bots) o.removeFromParent(); }
    window.__bots = []; window.__caches = [];
    const p1 = c.state.players[0].pos, cam = c.three.camera.position;
    let fx = p1[0] - cam.x, fz = p1[2] - cam.z; const n = Math.hypot(fx, fz); fx /= n; fz /= n;
    const rx = -fz, rz = fx;
    const placer = (o, { a, r, tourne = 0, k = 1, kx = 1, ky = 1, lean = 0 }) => {
      o.position.set(p1[0] + fx * a + rx * r, 0, p1[2] + fz * a + rz * r);
      const face = Math.atan2(-fx, -fz) + (tourne * Math.PI) / 180;
      o.rotation.set(0, face, 0);
      o.scale.set(B.baseScale * k * kx, B.baseScale * k * ky, B.baseScale * k * kx);
      if (lean) o.rotateX(lean);
      scene.add(o);
      window.__bots.push(o);
      return o;
    };
    const posMonde = (o) => o.getWorldPosition(new T.Vector3());
    const poseDecal = (m, a, r) => { m.position.x = p1[0] + fx * a + rx * r; m.position.z = p1[2] + fz * a + rz * r; };

    const w = window.__W;
    const cfg = {
      A: { charger: { m: 'barbarian', k: 0.9, lean: 0.28 }, shooter: { m: 'mage', kx: 0.85, ky: 1.1 }, heavy: { m: 'knight', k: 1.35, kx: 1.15 } },
      B: { charger: { m: 'knight_charger', tinte: '#E8742A' }, shooter: { m: 'knight_shooter', tinte: '#E0452B' }, heavy: { m: 'knight_heavy', tinte: '#2F7DE1' } },
      C: { charger: { m: 'rogue_charger' }, shooter: { m: 'rogue_shooter' }, heavy: { m: 'rogue_heavy' } },
    }[VARIANTE];

    // Teinte forte : tout sauf peau/yeux/armes — pour le knight, l'armure + le heaume prennent la couleur du type.
    const teinter = (o, hex) => { o.traverse((m) => {
      if (!m.isMesh || !m.material?.color) return;
      if (/face|eye|hair|skull|hand|foot|sword|knife|shield|crossbow|throwable|badge/i.test(m.name)) return;
      m.material = m.material.clone(); m.material.color.set(hex);
    }); };
    const lueur = (o) => { o.traverse((m) => { if (m.isMesh && m.material && 'emissive' in m.material) { m.material = m.material.clone(); m.material.emissive = new T.Color('#F7C325'); m.material.emissiveIntensity = 1.2; } }); };

    const poser = (o, clipNom, t) => {
      const inst = Object.values(B.M).find((i) => i.root === o);
      const clip = inst?.animations?.find((cl) => new RegExp(clipNom, 'i').test(cl.name));
      if (!clip) return;
      const mx = new T.AnimationMixer(o);
      mx.clipAction(clip).play();
      mx.update(t);
      mx.stopAllAction(); mx.uncacheRoot(o);
    };

    const out = {};
    for (const type of ['charger', 'shooter', 'heavy']) {
      const cf = cfg[type];
      const o = placer(B.M[cf.m].root, { ...POS[type], lean: cf.lean ?? 0, k: cf.k ?? 1, kx: cf.kx ?? 1, ky: cf.ky ?? 1, tourne: type === 'heavy' ? 20 : 0 });
      poser(o, type === 'charger' ? 'run' : type === 'heavy' ? 'block' : 'idle',
        type === 'charger' ? 0.35 : type === 'heavy' ? 0.3 : 0.55 + Math.random() * 0.4);
      if (type === 'shooter') { // bras droit braqué sur le joueur (visée)
        const bras = o.getObjectByName('upperarmr') ?? o.getObjectByName('upperarm.r') ?? o.getObjectByName('shoulderr');
        if (bras) bras.rotation.x -= 1.0;
      }
      if (cf.tinte) teinter(o, cf.tinte);
      const ar = B.attache(o, w[type], { k: VARIANTE === 'C' ? 2 : 1, haut: type === 'charger', devant: type === 'heavy' || (VARIANTE === 'A' && type === 'heavy') });
      out[type + 'Arme'] = ar;
      out[type] = o;
    }

    // Variante C : l'arme est le signe — ×2.5, face caméra, tenue là où elle se lit, lueur discrète.
    if (VARIANTE === 'C') {
      const posesArme = {
        charger: { pos: [0.25, 2.05, 0.1], cible: 'camera' },      // au-dessus de la tête, prête à lancer
        shooter: { pos: [0.35, 1.15, 0.4], cible: 'joueur' },      // braquée sur le joueur
        heavy: { pos: [0, 1.0, 0.45], cible: 'camera' },           // devant le torse comme un bouclier
      };
      for (const type of ['charger', 'shooter', 'heavy']) {
        const ar = out[type + 'Arme'];
        ar.removeFromParent();
        const o = out[type];
        o.add(ar);
        const { pos, cible } = posesArme[type];
        ar.position.set(pos[0] / o.scale.x, pos[1] / o.scale.y, pos[2] / o.scale.z);
        ar.scale.setScalar(2.5 / o.scale.x);
        o.updateMatrixWorld(true);
        const wp = ar.getWorldPosition(new T.Vector3());
        const dst = cible === 'joueur' ? new T.Vector3(p1[0], 1.1, p1[2]) : new T.Vector3(cam.x, cam.y, cam.z);
        ar.lookAt(dst);
        // lueur lisible, pas cramée
        ar.traverse((m) => { if (m.isMesh && m.material && 'emissive' in m.material) { m.material = m.material.clone(); m.material.emissive = new T.Color('#F7C325'); m.material.emissiveIntensity = 0.35; } });
      }
    }

    // Cache le décor qui coupe un bot à la caméra : rayons caméra → torse de chaque bot, on masque le premier
    // ancêtre « prop » touché (muret gardé pour l'échelle). Le joueur reste, les bots posés sont exclus.
    const GARDER = /muret|mur|wall|tile|tuile|herbe|plancher|sol|map|decor|scene|catapult|projectile|fighter|sticker|ring|slowmo/i;
    const PROP = /plate|plat|rocher|tonneau|barrel|boulder|prop|muret|mur|caisse|crate|poteau|rock|stone/i;
    for (const type of ['charger', 'shooter', 'heavy']) {
      for (const h of [1.2, 0.5]) {
        const tete = posMonde(out[type]).clone(); tete.y += h * out[type].scale.y;
        const dir = tete.clone().sub(cam).normalize();
        const ray = new T.Raycaster(new T.Vector3(cam.x, cam.y, cam.z), dir, 0.1, tete.distanceTo(cam) - 0.8);
        for (const hit of ray.intersectObjects(scene.children, true)) {
          let o = hit.object;
          let dansBots = false;
          for (const b of window.__bots) { let p = o; while (p) { if (p === b) { dansBots = true; break; } p = p.parent; } if (dansBots) break; }
          if (dansBots || GARDER.test(o.name) || !o.visible) continue;
          while (o.parent && o.parent !== scene && !GARDER.test(o.parent.name) && !/fighter/i.test(o.parent.name)) o = o.parent;
          if (GARDER.test(o.name) || !o.visible) continue;
          if (PROP.test(o.name) || o.isMesh || o.isGroup) { o.visible = false; (window.__caches ??= []).push(o.name || o.type); break; }
        }
      }
    }

    // Télécopies : chevrons du Charger vers le joueur + ligne de visée du Shooter + anneau du Heavy.
    const ch = B.chevrons();
    poseDecal(ch, POS.charger.a - 1.5, POS.charger.r);
    ch.rotation.z = Math.atan2(rx, fx);
    scene.add(ch); window.__bots.push(ch);
    const lv = B.ligneVisee();
    const s = posMonde(out.shooter);
    const dep = new T.Vector3(s.x, 1.25, s.z);
    const pj = new T.Vector3(p1[0], 1.15, p1[2]);
    lv.position.copy(dep.clone().add(pj).multiplyScalar(0.5));
    const d = pj.clone().sub(dep);
    lv.scale.y = d.length();
    // Aligne le cylindre (axe Y) sur la direction de tir.
    lv.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize());
    scene.add(lv); window.__bots.push(lv);
    const an = B.anneau(); poseDecal(an, POS.heavy.a, POS.heavy.r); scene.add(an); window.__bots.push(an);

    if (VARIANTE === 'B') {
      for (const type of ['charger', 'shooter', 'heavy']) {
        const sp = B.spriteCanvas(B.stickerCv(type), 0.9);
        const tete = posMonde(out[type]);
        sp.position.set(tete.x, tete.y + 2.3, tete.z);
        scene.add(sp); window.__bots.push(sp);
      }
    }
    scene.traverse((o) => o.updateMatrix());
    c.three.render();

    const cam2 = c.three.camera;
    const pr = (v) => { v.project(cam2); return [Math.round((v.x + 1) / 2 * innerWidth), Math.round((1 - v.y) / 2 * innerHeight)]; };
    window.__geo = {};
    for (const t of ['charger', 'shooter', 'heavy']) {
      const v = posMonde(out[t]);
      window.__geo[t] = { tete: pr(new T.Vector3(v.x, v.y + 2.0 * (out[t].scale.y / B.baseScale), v.z)), pieds: pr(v) };
    }
    window.__geo.joueur = { tete: pr(new T.Vector3(p1[0], 1.8, p1[2])), pieds: pr(new T.Vector3(p1[0], 0, p1[2])) };
    window.__geo.caches = window.__caches ?? [];
  }, { VARIANTE, POS });
  await dort(200);
  writeFileSync(join(DIR, `${VARIANTE}.png`), await page.screenshot());
  const g = await page.evaluate(() => window.__geo);
  geo[VARIANTE] = g;
  console.log(`${VARIANTE}.png écrit`, JSON.stringify(g));
}
writeFileSync(join(DIR, 'geo.json'), JSON.stringify(geo, null, 1));
await browser.close();
