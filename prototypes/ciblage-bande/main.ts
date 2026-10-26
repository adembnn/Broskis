// Throwaway prototype for issue #26 (run-toward vs nearest-only target lock against a gang).
// NEVER imported by the game. Served by `npm run proto:ciblage` on the LAN for phone testing.
import * as THREE from 'three';
import { palette, joueurs, ui, maps } from '../../src/art/tokens.js';
import { createToonMaterial } from '../../src/scene/render/toon';
import { readStick } from '../../src/ui/touch/stick';
import { TOUCH_LAYOUT, MIN_TARGET } from '../../src/ui/touch/layout';

// ---------------------------------------------------------------------------
// TUNING — every threshold of the experiment lives here.
// ---------------------------------------------------------------------------
const TUNING = {
  arenaRadius: 11,          // m, flat round arena (~ the 24 m maps)
  playerSpeed: 5.5,
  botSpeed: [1.6, 2.6],     // min / max wander speed
  botFire: [2.5, 4.0],      // s between bot shots (staggered per bot)
  botShotSpeed: 8,          // slow, dodgeable
  playerShotSpeed: 16,
  projRadius: 0.18,
  hitRadius: 0.75,          // fighter body radius for projectile hits
  chest: 1.0,               // aim height (m), like leadTarget's +1.0
  lead: 0.7,                // partial lead factor (combat.ts k)
  chargeFullS: 1.0,
  cooldownS: 0.6,
  knockback: 3.2,
  botHitsToPop: 3,
  respawnS: 2,
  roundS: 120,
  glyphY: 2.15,             // lock glyph height above the target's feet
  // A · run-toward : on ne bascule que vers un bot DANS le cône de course (degrés),
  // stick franchement poussé, nettement meilleur que la cible, tenu holdS secondes.
  A: { coneDeg: 30, minStick: 0.7, marginDeg: 20, holdS: 0.25 },
  B: { switchMarginM: 1.0, holdS: 0.25 },              // nearest-only : hystérésis distance + maintien
  tap: { maxMs: 250, maxPx: 12, pickPx: 70, stickyOffscreenS: 4 }, // appui court = tap-to-lock
  cam: { distance: 6.5, hauteur: 3.6, lateral: 2, visee: 0.62, viseeHauteur: -0.4, lissage: 0.12, fov: 55 },
};

const R = TUNING.arenaRadius;
const map = maps.archipel.palette;

// ---------------------------------------------------------------------------
// Renderer / scene
// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
document.getElementById('app')!.append(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(map.fond);
scene.fog = new THREE.Fog(map.fond, 28, 90);
scene.add(new THREE.HemisphereLight('#E3E2DC', map.matiere, 0.85));
const sun = new THREE.DirectionalLight('#FFF3E2', 2.3);
sun.position.set(-14, 7.5, 3);
scene.add(sun);

const camera = new THREE.PerspectiveCamera(TUNING.cam.fov, innerWidth / innerHeight, 0.1, 200);
addEventListener('resize', () => {
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
});

// Arena disc + ring edge.
{
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(R, R * 0.92, 0.8, 48), createToonMaterial(map.sol));
  disc.position.y = -0.4;
  scene.add(disc);
  const edge = new THREE.Mesh(new THREE.TorusGeometry(R, 0.1, 8, 64), createToonMaterial(map.matiere));
  edge.rotation.x = Math.PI / 2;
  edge.position.y = 0.02;
  scene.add(edge);
}

// ---------------------------------------------------------------------------
// Fighters (capsules — look is not what this prototype measures)
// ---------------------------------------------------------------------------
interface Fighter {
  name: string;
  root: THREE.Group;
  hitMesh: THREE.Mesh;   // grosse capsule invisible (repli de raycast du tap)
  mat: THREE.MeshToonMaterial;
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  alive: boolean;
  respawnT: number;
  hits: number;         // hits taken (bots: pop at 3)
  flashT: number;
  // bot AI
  wp: THREE.Vector3;
  speed: number;
  fireT: number;
  baseColor: THREE.Color;
}

function makeFighter(name: string, color: string, x: number, z: number): Fighter {
  const root = new THREE.Group();
  const mat = createToonMaterial(color);
  const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.45, 0.9, 6, 14), mat);
  body.position.y = 0.95;
  root.add(body);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 8), createToonMaterial(ui.vinyle));
  nose.position.set(0, 1.45, 0.4);
  root.add(nose);
  const hitMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.9, 1.2, 4, 8),
    new THREE.MeshBasicMaterial({ visible: false }));
  hitMesh.position.y = 1.0;
  root.add(hitMesh);
  root.position.set(x, 0, z);
  scene.add(root);
  return {
    name, root, hitMesh, mat, baseColor: new THREE.Color(color),
    pos: root.position, vel: new THREE.Vector3(), alive: true, respawnT: 0, hits: 0, flashT: 0,
    wp: new THREE.Vector3(x, 0, z), speed: 2, fireT: 2 + Math.random() * 3,
  };
}

const player = makeFighter('YOU', joueurs.p1.principal, 0, R * 0.55);
const bots = [
  makeFighter('BOT-1', joueurs.p2.principal, -R * 0.4, -R * 0.4),
  makeFighter('BOT-2', map.accent, R * 0.45, -R * 0.35),
  makeFighter('BOT-3', palette.matiere, 0, -R * 0.65),
];

// Lock glyph: ground ring + floating chevron, pops on switch.
const glyph = new THREE.Group();
const ring2 = new THREE.Mesh(new THREE.TorusGeometry(0.85, 0.11, 8, 32),
  new THREE.MeshBasicMaterial({ color: ui.encre, toneMapped: false }));
ring2.rotation.x = Math.PI / 2;
ring2.position.y = 0.045;      // dessous : le noir déborde sur les côtés, pas au-dessus
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.85, 0.09, 8, 32),
  new THREE.MeshBasicMaterial({ color: palette.danger, toneMapped: false }));
ring.rotation.x = Math.PI / 2;
ring.position.y = 0.115;       // dessus : le jaune domine vu de la caméra haute
const chev = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.5, 4),
  new THREE.MeshBasicMaterial({ color: palette.danger, toneMapped: false }));
chev.rotation.x = Math.PI;
chev.position.y = TUNING.glyphY;
glyph.add(ring2, ring, chev);
scene.add(glyph);
let glyphPop = 0;

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------
type Variant = 'A' | 'B';
const state = {
  variant: (new URLSearchParams(location.search).get('v') === 'B' ? 'B' : 'A') as Variant,
  target: null as Fighter | null,
  charging: false,
  charge: 0,
  cooldown: 0,
  timeLeft: TUNING.roundS,
  over: false,
  taps: 0,
  tapMode: 'OVERRIDABLE' as 'STICKY' | 'OVERRIDABLE',
  tapSticky: false,      // verrou par tap en mode STICKY (gel de l'auto-switch)
  tapOffscreenT: 0,
  switches: 0,
  roundS: 0,
  shots: 0,
  hitsLocked: 0,
  hitsOther: 0,
  misses: 0,
  timesHit: 0,
};
// Hysteresis bookkeeping.
let candidate: Fighter | null = null;
let candidateT = 0;

interface Proj { mesh: THREE.Mesh; vel: THREE.Vector3; from: Fighter | null; ttl: number; aimBot: Fighter | null }
const projs: Proj[] = [];
const projGeo = new THREE.SphereGeometry(TUNING.projRadius, 10, 10);
const projMatP = new THREE.MeshBasicMaterial({ color: joueurs.p1.principal, toneMapped: false });
const projMatB = new THREE.MeshBasicMaterial({ color: ui.encre, toneMapped: false });

// ---------------------------------------------------------------------------
// Targeting — the two variants
// ---------------------------------------------------------------------------
const _d = new THREE.Vector3();
const _stickWorld = new THREE.Vector3();

/** Angle (deg) entre la direction monde du stick et la direction joueur → bot. */
function stickAngleTo(b: Fighter): number {
  const fwd = _stickWorld.set(Math.sin(camYaw), 0, Math.cos(camYaw));
  const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
  const world = new THREE.Vector3().addScaledVector(fwd, stickY).addScaledVector(right, stickX);
  if (world.lengthSq() < 1e-6) return 180;
  return THREE.MathUtils.radToDeg(world.normalize().angleTo(_d.subVectors(b.pos, player.pos).setY(0).normalize()));
}
function nearest(live: Fighter[]): Fighter {
  return live.reduce((a, b) => (a.pos.distanceTo(player.pos) <= b.pos.distanceTo(player.pos) ? a : b));
}

/** La cible est-elle dans le champ de la caméra ? (pour lever un verrou STICKY) */
function targetOnScreen(): boolean {
  if (!state.target) return false;
  const v = _d.copy(state.target.pos).setY(TUNING.chest).project(camera);
  return v.z < 1 && Math.abs(v.x) <= 1.05 && Math.abs(v.y) <= 1.05;
}

/** Appui bref sur la scène → verrouille le bot le plus proche du doigt (tolérant : 70 px ou grosse capsule). */
const raycaster = new THREE.Raycaster();
function tapLock(clientX: number, clientY: number): boolean {
  const px = (clientX / innerWidth) * 2 - 1;
  const py = -(clientY / innerHeight) * 2 + 1;
  const live = bots.filter((b) => b.alive);
  // 1) point du torse projeté à l'écran, le plus proche du tap (< pickPx)
  let best: Fighter | null = null, bestD = TUNING.tap.pickPx;
  for (const b of live) {
    const v = _d.copy(b.pos).setY(TUNING.chest).project(camera);
    if (v.z > 1) continue;
    const d = Math.hypot((v.x - px) * innerWidth / 2, (v.y - py) * innerHeight / 2);
    if (d < bestD) { bestD = d; best = b; }
  }
  // 2) repli : rayon 3D sur une grosse capsule invisible autour de chaque bot
  if (!best) {
    raycaster.setFromCamera(new THREE.Vector2(px, py), camera);
    const hits = raycaster.intersectObjects(live.map((b) => b.hitMesh), false);
    if (hits.length) best = bots.find((b) => b.hitMesh === hits[0].object) ?? null;
  }
  if (!best) return false;
  state.taps++;
  setTarget(best);
  state.tapSticky = state.tapMode === 'STICKY';
  state.tapOffscreenT = 0;
  return true;
}

function pickTarget(dt: number): void {
  const live = bots.filter((b) => b.alive);
  if (!live.length) { state.target = null; return; }
  if (!state.target || !state.target.alive) {
    setTarget(nearest(live));                    // cible morte → la plus proche
    candidate = state.target; candidateT = 0;
    state.tapSticky = false;
    return;
  }
  if (state.charging) return;                    // target FROZEN while charging (auto-switch only)
  // Verrou STICKY : l'auto-switch est suspendu tant que la cible reste vivante et à l'écran
  // (levé si elle reste hors champ > tap.stickyOffscreenS).
  if (state.tapSticky) {
    state.tapOffscreenT = targetOnScreen() ? 0 : state.tapOffscreenT + dt;
    if (state.tapOffscreenT < TUNING.tap.stickyOffscreenS) return;
    state.tapSticky = false;
  }

  let best: Fighter | null = null;
  if (state.variant === 'A') {
    const A = TUNING.A;
    if (stickMag >= A.minStick) {
      const angled = live.map((b) => ({ b, a: stickAngleTo(b) })).sort((x, y) => x.a - y.a);
      const c = angled[0];
      const cur = angled.find((e) => e.b === state.target)!;
      if (c.b !== state.target && c.a <= A.coneDeg && (cur.a > A.coneDeg || c.a <= cur.a - A.marginDeg)) best = c.b;
    }
    // stick relâché ou cible toujours dans le cône → on garde (jamais de saut vers "le plus proche")
  } else {
    const n = nearest(live);
    if (n !== state.target && n.pos.distanceTo(player.pos) < state.target.pos.distanceTo(player.pos) - TUNING.B.switchMarginM) best = n;
  }

  if (!best || best === state.target) { candidate = state.target; candidateT = 0; return; }
  if (candidate === best) candidateT += dt; else { candidate = best; candidateT = 0; }
  const holdS = state.variant === 'A' ? TUNING.A.holdS : TUNING.B.holdS;
  if (candidateT >= holdS) setTarget(best);
}

function setTarget(f: Fighter | null): void {
  if (state.target === f) return;
  state.target = f;
  state.switches++;
  glyphPop = 1;
}

// ---------------------------------------------------------------------------
// Camera — port of CameraRig (chase cam framing player + locked target)
// ---------------------------------------------------------------------------
let camYaw = Math.PI;
const camAnchor = player.pos.clone();
const camLook = new THREE.Vector3();
const _want = new THREE.Vector3();
const expF = (dt: number, tau: number) => 1 - Math.exp(-dt / Math.max(tau, 1e-4));

function updateCamera(dt: number): void {
  const t = state.target;
  if (t) {
    const ty = Math.atan2(t.pos.x - player.pos.x, t.pos.z - player.pos.z);
    let d = ty - camYaw;
    while (d > Math.PI) d -= 2 * Math.PI;
    while (d < -Math.PI) d += 2 * Math.PI;
    camYaw += d * expF(dt, TUNING.cam.lissage);
  }
  const k = expF(dt, TUNING.cam.lissage);
  camAnchor.lerp(player.pos, k);
  const fx = Math.sin(camYaw), fz = Math.cos(camYaw);
  _want.set(camAnchor.x - fx * TUNING.cam.distance - fz * TUNING.cam.lateral,
    camAnchor.y + TUNING.cam.hauteur,
    camAnchor.z - fz * TUNING.cam.distance + fx * TUNING.cam.lateral);
  camera.position.lerp(_want, t ? 1 : k); // no decor collision in the proto
  const aim = t ? t.pos : new THREE.Vector3(camAnchor.x + fx * 4, 0, camAnchor.z + fz * 4);
  camLook.lerp(new THREE.Vector3(camAnchor.x, camAnchor.y + 1.2, camAnchor.z).lerp(
    new THREE.Vector3(aim.x, aim.y + TUNING.chest, aim.z), TUNING.cam.visee)
    .add(new THREE.Vector3(0, TUNING.cam.viseeHauteur, 0)), k);
  camera.up.set(0, 1, 0);
  camera.lookAt(camLook);
}

// ---------------------------------------------------------------------------
// Controls — floating stick + FIRE (Brawl Stars style, real pointer events)
// ---------------------------------------------------------------------------
const css = document.createElement('style');
css.textContent = `
  .tl { position:fixed; inset:0; z-index:5; pointer-events:none; }
  .tap-zone { position:absolute; inset:0; pointer-events:auto; touch-action:none; }
  .stick-zone { position:absolute; left:0; top:0; bottom:0; width:${TOUCH_LAYOUT.stickZone * 100}%; pointer-events:auto; touch-action:none; }
  .stick { position:absolute; width:${TOUCH_LAYOUT.stick.base}px; height:${TOUCH_LAYOUT.stick.base}px; margin:${-TOUCH_LAYOUT.stick.base / 2}px;
    border-radius:50%; background:${ui.voile}; border:${ui.trait}px solid ${ui.vinyle}; opacity:.4; pointer-events:none; }
  .stick.on { opacity:1; }
  .knob { position:absolute; left:50%; top:50%; width:${TOUCH_LAYOUT.stick.knob}px; height:${TOUCH_LAYOUT.stick.knob}px; margin:${-TOUCH_LAYOUT.stick.knob / 2}px;
    border-radius:50%; background:${joueurs.p1.principal}; border:${ui.trait}px solid ${ui.encre}; }
  .fire { position:absolute; right:calc(26px + env(safe-area-inset-right)); bottom:calc(22px + env(safe-area-inset-bottom));
    width:${Math.max(MIN_TARGET, TOUCH_LAYOUT.fire.size)}px; height:${Math.max(MIN_TARGET, TOUCH_LAYOUT.fire.size)}px;
    border-radius:50%; pointer-events:auto; touch-action:none; border:${ui.trait}px solid ${ui.encre};
    background:${joueurs.p1.principal}; color:${ui.encre}; font:700 22px sans-serif;
    display:grid; place-items:center; overflow:hidden; -webkit-tap-highlight-color:transparent; }
  .fire .charge { position:absolute; inset:0; border-radius:50%; background:${ui.alerte}; transform:scale(0); }
  .fire .lbl { position:relative; z-index:1; color:${ui.vinyle}; -webkit-text-stroke:1px ${ui.encre}; paint-order:stroke fill; }
  .fire.cooling { background:${ui.carton}; }
  .hud-top { position:absolute; top:calc(6px + env(safe-area-inset-top)); left:calc(10px + env(safe-area-inset-left)); right:calc(10px + env(safe-area-inset-right));
    display:flex; gap:9px; align-items:baseline; font:700 13px/1.3 sans-serif; color:${ui.vinyle};
    text-shadow:0 2px 0 ${ui.encre}, -1px 0 0 ${ui.encre}, 1px 0 0 ${ui.encre}, 0 -1px 0 ${ui.encre}; pointer-events:none; flex-wrap:wrap; }
  .hud-top b { color:${ui.alerte}; }
  .variants { position:absolute; left:50%; bottom:calc(10px + env(safe-area-inset-bottom)); transform:translateX(-50%);
    display:flex; gap:8px; pointer-events:auto; }
  .variants button { font:700 13px sans-serif; padding:8px 14px; border-radius:${ui.rayon}px;
    border:${ui.trait}px solid ${ui.encre}; background:${ui.papier}; color:${ui.encre}; }
  .variants button.on { background:${ui.alerte}; }
  .summary { position:absolute; inset:0; display:none; place-items:center; background:${ui.voile}; pointer-events:auto; }
  .summary .card { background:${ui.papier}; border:${ui.trait}px solid ${ui.encre}; border-radius:${ui.rayon}px;
    padding:22px 30px; font:700 18px/1.6 sans-serif; color:${ui.encre}; text-align:center; box-shadow:0 ${ui.epaisseur}px 0 ${ui.encre}; }
  .summary h2 { margin:0 0 8px; font-size:26px; }
  .summary button { margin-top:14px; font:700 16px sans-serif; padding:12px 22px; border-radius:${ui.rayon}px;
    border:${ui.trait}px solid ${ui.encre}; background:${ui.alerte}; color:${ui.encre}; }
`;
document.head.append(css);

const layer = document.createElement('div');
layer.className = 'tl';
document.body.append(layer);

// Tap-to-lock : toute la scène sauf les boutons (le tap-zone est SOUS la zone stick et les boutons).
const tapzone = document.createElement('div'); tapzone.className = 'tap-zone';
layer.append(tapzone);
let tapStart: { x: number; y: number; t: number; id: number } | null = null;
tapzone.addEventListener('pointerdown', (e) => { tapStart = { x: e.clientX, y: e.clientY, t: performance.now(), id: e.pointerId }; });
tapzone.addEventListener('pointerup', (e) => {
  if (tapStart?.id !== e.pointerId) return;
  const ok = performance.now() - tapStart.t < TUNING.tap.maxMs && Math.hypot(e.clientX - tapStart.x, e.clientY - tapStart.y) < TUNING.tap.maxPx;
  tapStart = null;
  if (ok && !state.over) tapLock(e.clientX, e.clientY);
});
tapzone.addEventListener('pointercancel', () => { tapStart = null; });

// Stick
const zone = document.createElement('div'); zone.className = 'stick-zone';
const stickEl = document.createElement('div'); stickEl.className = 'stick';
const knob = document.createElement('div'); knob.className = 'knob';
stickEl.append(knob); layer.append(zone, stickEl);
const L = TOUCH_LAYOUT.stick;
const restStick = () => {
  stickEl.classList.remove('on');
  stickEl.style.left = `calc(${L.restLeft}px + env(safe-area-inset-left))`;
  stickEl.style.top = `calc(100% - ${L.restBottom}px - env(safe-area-inset-bottom))`;
  knob.style.transform = '';
};
restStick();

let stickX = 0, stickY = 0, stickMag = 0, finger: number | null = null, ox = 0, oy = 0, stickT = 0;
const stickDir = new THREE.Vector3();
function setStick(x: number, y: number): void {
  stickX = x; stickY = y; stickMag = Math.hypot(x, y);
  if (stickMag > 0.05) stickDir.set(x, 0, y).normalize();
}
zone.addEventListener('pointerdown', (e) => {
  if (finger !== null) return;
  finger = e.pointerId;
  zone.setPointerCapture(e.pointerId);
  ox = e.clientX; oy = e.clientY; stickT = performance.now();
  const r = layer.getBoundingClientRect();
  stickEl.style.left = `${ox - r.left}px`;
  stickEl.style.top = `${oy - r.top}px`;
  stickEl.classList.add('on');
});
zone.addEventListener('pointermove', (e) => {
  if (e.pointerId !== finger) return;
  const s = readStick(e.clientX - ox, e.clientY - oy, L.maxRadius, L.deadzone);
  knob.style.transform = `translate(${s.knobX}px, ${s.knobY}px)`;
  setStick(s.x, s.y);
});
const releaseStick = (e: PointerEvent) => {
  if (e.pointerId !== finger) return;
  finger = null; setStick(0, 0); restStick();
  // Appui bref et sans déplacement dans la zone stick = tap-to-lock (les bots sont souvent à gauche).
  if (!state.over && performance.now() - stickT < TUNING.tap.maxMs &&
      Math.hypot(e.clientX - ox, e.clientY - oy) < TUNING.tap.maxPx) tapLock(e.clientX, e.clientY);
};
zone.addEventListener('pointerup', releaseStick);
zone.addEventListener('pointercancel', releaseStick);

// FIRE button
const fireBtn = document.createElement('button');
fireBtn.className = 'fire';
fireBtn.innerHTML = '<span class="charge"></span><span class="lbl">FIRE</span>';
layer.append(fireBtn);
const chargeEl = fireBtn.querySelector('.charge') as HTMLElement;
let fireFinger: number | null = null;
fireBtn.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (fireFinger !== null || state.cooldown > 0 || state.over) return;
  fireFinger = e.pointerId;
  fireBtn.setPointerCapture(e.pointerId);
  state.charging = true;
  state.charge = 0;
});
const fireRelease = (e: PointerEvent) => {
  if (e.pointerId !== fireFinger) return;
  fireFinger = null;
  if (state.charging) { state.charging = false; shoot(); }
};
fireBtn.addEventListener('pointerup', fireRelease);
fireBtn.addEventListener('pointercancel', fireRelease);

// HUD + variant bar + summary
const hud = document.createElement('div'); hud.className = 'hud-top'; layer.append(hud);
const vbar = document.createElement('div'); vbar.className = 'variants';
const tapBtn = document.createElement('button');
tapBtn.id = 'tap-mode';
tapBtn.addEventListener('click', () => {
  state.tapMode = state.tapMode === 'STICKY' ? 'OVERRIDABLE' : 'STICKY';
  if (state.tapMode === 'OVERRIDABLE') state.tapSticky = false;
});
vbar.append(tapBtn);
for (const v of ['A', 'B'] as const) {
  const b = document.createElement('button');
  b.textContent = v === 'A' ? 'A · RUN-TOWARD' : 'B · NEAREST';
  b.dataset.v = v;
  b.addEventListener('click', () => setVariant(v));
  vbar.append(b);
}
layer.append(vbar);
const summary = document.createElement('div'); summary.className = 'summary';
layer.append(summary);

function setVariant(v: Variant): void {
  state.variant = v;
  history.replaceState(null, '', `?v=${v}`);
  reset();
}
function reset(): void {
  state.target = null; state.charging = false; state.charge = 0; state.cooldown = 0;
  state.timeLeft = TUNING.roundS; state.over = false;
  state.switches = 0; state.roundS = 0;
  state.taps = 0; state.tapSticky = false; state.tapOffscreenT = 0;
  state.shots = 0; state.hitsLocked = 0; state.hitsOther = 0; state.misses = 0; state.timesHit = 0;
  candidate = null; candidateT = 0;
  for (const p of projs) p.mesh.removeFromParent();
  projs.length = 0;
  player.pos.set(0, 0, R * 0.55);
  bots.forEach((b, i) => {
    b.pos.set([-R * 0.4, R * 0.45, 0][i], 0, [-R * 0.4, -R * 0.35, -R * 0.65][i]);
    b.alive = true; b.hits = 0; b.root.visible = true; b.root.scale.setScalar(1);
    b.wp.copy(b.pos); b.fireT = 1.5 + i * 1.1;
  });
  summary.style.display = 'none';
}

// ---------------------------------------------------------------------------
// Combat
// ---------------------------------------------------------------------------
const _aim = new THREE.Vector3();
function shoot(): void {
  if (state.cooldown > 0) return;
  state.cooldown = TUNING.cooldownS;
  state.shots++;
  const mesh = new THREE.Mesh(projGeo, projMatP);
  mesh.position.copy(player.pos).setY(TUNING.chest);
  let dir: THREE.Vector3;
  if (state.target) {
    const d = player.pos.distanceTo(state.target.pos);
    const tof = Math.min(0.8, d / TUNING.playerShotSpeed);
    _aim.copy(state.target.pos).addScaledVector(state.target.vel, tof * TUNING.lead).setY(TUNING.chest);
    dir = _aim.sub(mesh.position).normalize();
  } else {
    dir = new THREE.Vector3(stickDir.x || 0, 0, stickDir.z || -1);
  }
  projs.push({ mesh, vel: dir.multiplyScalar(TUNING.playerShotSpeed), from: player, ttl: 2.5, aimBot: state.target });
  scene.add(mesh);
}

function botShoot(b: Fighter): void {
  const mesh = new THREE.Mesh(projGeo, projMatB);
  mesh.position.copy(b.pos).setY(TUNING.chest);
  const d = b.pos.distanceTo(player.pos);
  const tof = Math.min(0.8, d / TUNING.botShotSpeed);
  _aim.copy(player.pos).addScaledVector(player.vel, tof * TUNING.lead).setY(TUNING.chest);
  const dir = _aim.sub(mesh.position).normalize().multiplyScalar(TUNING.botShotSpeed);
  projs.push({ mesh, vel: dir, from: b, ttl: 3.5, aimBot: player });
  scene.add(mesh);
}

function hit(f: Fighter, p: Proj): void {
  const dir = p.vel.clone().setY(0).normalize();
  f.vel.addScaledVector(dir, TUNING.knockback);
  f.flashT = 1;
  if (f === player) {
    if (p.from !== player) state.timesHit++;
    return;
  }
  f.hits++;
  if (p.from === player) {
    if (p.aimBot === f) state.hitsLocked++; else state.hitsOther++;
  }
  if (f.hits >= TUNING.botHitsToPop) {
    f.alive = false;
    f.respawnT = TUNING.respawnS;
    f.hits = 0;
    f.root.visible = false;
  }
}

function updateProjs(dt: number): void {
  for (let i = projs.length - 1; i >= 0; i--) {
    const p = projs[i];
    p.ttl -= dt;
    p.mesh.position.addScaledVector(p.vel, dt);
    // First fighter in the path, either side.
    const targets = [player, ...bots].filter((f) => f.alive && f !== p.from);
    let hitF: Fighter | null = null;
    for (const f of targets) {
      const dx = p.mesh.position.x - f.pos.x, dz = p.mesh.position.z - f.pos.z;
      if (dx * dx + dz * dz < TUNING.hitRadius * TUNING.hitRadius) { hitF = f; break; }
    }
    if (hitF) { hit(hitF, p); p.mesh.removeFromParent(); projs.splice(i, 1); continue; }
    if (p.ttl <= 0 || p.mesh.position.length() > R + 6) {
      if (p.from === player) state.misses++;
      p.mesh.removeFromParent(); projs.splice(i, 1);
    }
  }
}

// ---------------------------------------------------------------------------
// Bots — wander (sometimes toward another bot = crossing), then shoot back
// ---------------------------------------------------------------------------
function updateBots(dt: number): void {
  for (const b of bots) {
    if (!b.alive) {
      b.respawnT -= dt;
      if (b.respawnT <= 0) {
        const a = Math.random() * Math.PI * 2;
        b.pos.set(Math.cos(a) * (R - 1.5), 0, Math.sin(a) * (R - 1.5));
        b.alive = true; b.root.visible = true; b.root.scale.setScalar(0.1);
      }
      continue;
    }
    b.root.scale.lerp(new THREE.Vector3(1, 1, 1), expF(dt, 0.25)); // pop-in
    if (b.pos.distanceTo(b.wp) < 0.8) {
      // New waypoint: 30 % chance to head near another bot (the crossing case).
      if (Math.random() < 0.3) {
        const other = bots[Math.floor(Math.random() * bots.length)];
        b.wp.set(other.pos.x + (Math.random() - 0.5) * 3, 0, other.pos.z + (Math.random() - 0.5) * 3);
      } else {
        const a = Math.random() * Math.PI * 2, r = Math.random() * (R - 2);
        b.wp.set(Math.cos(a) * r, 0, Math.sin(a) * r);
      }
      b.wp.clampLength(0, R - 1.2);
      b.speed = TUNING.botSpeed[0] + Math.random() * (TUNING.botSpeed[1] - TUNING.botSpeed[0]);
    }
    _d.subVectors(b.wp, b.pos).setY(0);
    if (_d.lengthSq() > 0.01) b.pos.addScaledVector(_d.normalize(), b.speed * dt);
    b.pos.addScaledVector(b.vel, dt);                    // knockback
    b.vel.multiplyScalar(Math.max(0, 1 - dt * 6));
    b.pos.clampLength(0, R - 0.8);
    b.fireT -= dt;
    if (b.fireT <= 0 && !state.over) {
      botShoot(b);
      b.fireT = TUNING.botFire[0] + Math.random() * (TUNING.botFire[1] - TUNING.botFire[0]);
    }
    b.root.lookAt(player.pos.x, b.pos.y, player.pos.z);
  }
}

// ---------------------------------------------------------------------------
// HUD + end
// ---------------------------------------------------------------------------
const botName = () => state.target ? state.target.name : '—';
function updateHud(): void {
  const spm = state.roundS > 1 ? (state.switches / state.roundS * 60).toFixed(0) : '0';
  hud.innerHTML =
    `<span>VARIANT <b>${state.variant}</b></span>` +
    `<span>TARGET <b>${botName()}</b></span>` +
    `<span>SWITCHES <b>${spm}/min</b></span>` +
    `<span>SHOTS <b>${state.shots}</b> · ON TARGET <b>${state.hitsLocked}</b> · OTHER BOT <b>${state.hitsOther}</b> · MISS <b>${state.misses}</b></span>` +
    `<span>HIT <b>${state.timesHit}×</b></span>` +
    `<span>TAPS <b>${state.taps}</b></span>` +
    `<span style="margin-left:auto">⏱ <b>${Math.ceil(state.timeLeft)}s</b></span>`;
  tapBtn.textContent = `TAP: ${state.tapMode}`;
  tapBtn.classList.toggle('on', state.tapMode === 'STICKY');
  for (const b of vbar.querySelectorAll('button')) {
    if ((b as HTMLElement).dataset.v) b.classList.toggle('on', (b as HTMLElement).dataset.v === state.variant);
  }
}
function endRound(): void {
  state.over = true;
  const other = state.variant === 'A' ? 'B' : 'A';
  const spm = state.roundS > 1 ? (state.switches / state.roundS * 60).toFixed(0) : '0';
  summary.innerHTML = `<div class="card"><h2>VARIANT ${state.variant} — DONE</h2>` +
    `Target switches: <b>${spm}/min</b><br>` +
    `Shots ${state.shots} · on target ${state.hitsLocked} · other bot ${state.hitsOther} · miss ${state.misses}<br>` +
    `Times you were hit: ${state.timesHit}<br>` +
    `<button id="play-other">PLAY VARIANT ${other}</button></div>`;
  summary.style.display = 'grid';
  summary.querySelector('#play-other')!.addEventListener('click', () => setVariant(other));
}

// ---------------------------------------------------------------------------
// Loop
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();
function tick(): void {
  const dt = Math.min(clock.getDelta(), 0.05);
  if (!state.over) {
    state.timeLeft -= dt;
    state.roundS += dt;
    if (state.timeLeft <= 0) endRound();
  }
  // Player movement, relative to camera yaw.
  const right = new THREE.Vector3(-Math.cos(camYaw), 0, Math.sin(camYaw));
  const fwd = new THREE.Vector3(Math.sin(camYaw), 0, Math.cos(camYaw));
  const mv = fwd.multiplyScalar(stickY).addScaledVector(right, stickX);
  if (mv.lengthSq() > 0.001 && !state.over) player.pos.addScaledVector(mv.normalize(), TUNING.playerSpeed * dt);
  player.pos.clampLength(0, R - 0.8);
  player.pos.addScaledVector(player.vel, dt);
  player.vel.multiplyScalar(Math.max(0, 1 - dt * 6));
  player.pos.clampLength(0, R - 0.8);
  player.root.lookAt(state.target ? state.target.pos.x : player.pos.x, player.pos.y, state.target ? state.target.pos.z : player.pos.z + 1);

  // Charge / cooldown.
  if (state.charging) {
    state.charge = Math.min(1, state.charge + dt / TUNING.chargeFullS);
    chargeEl.style.transform = `scale(${state.charge})`;
  } else {
    chargeEl.style.transform = 'scale(0)';
  }
  state.cooldown = Math.max(0, state.cooldown - dt);
  fireBtn.classList.toggle('cooling', state.cooldown > 0);

  pickTarget(dt);
  updateBots(dt);
  updateProjs(dt);
  updateCamera(dt);

  // Glyph on target.
  glyph.visible = !!state.target?.alive;
  if (state.target) {
    glyph.position.set(state.target.pos.x, 0, state.target.pos.z);
    glyphPop = Math.max(0, glyphPop - dt * 5);
    chev.position.y = TUNING.glyphY + Math.sin(clock.elapsedTime * 4) * 0.12;
    glyph.scale.setScalar(1 + 0.5 * Math.sin(glyphPop * Math.PI));
  }
  // Hit flash.
  for (const f of [player, ...bots]) {
    f.flashT = Math.max(0, f.flashT - dt * 4);
    f.mat.color.copy(f.baseColor).lerp(new THREE.Color(palette.lumiere), f.flashT);
  }
  updateHud();
  renderer.render(scene, camera);
  requestAnimationFrame(tick);
}
reset();
tick();

// ---------------------------------------------------------------------------
// Test hooks (automated capture only — NOT a player control scheme)
// ---------------------------------------------------------------------------
interface ProtoApi {
  state: typeof state & { camYaw: number; playerPos: [number, number, number]; bots: { name: string; x: number; z: number; alive: boolean }[] };
  setVariant(v: Variant): void;
  stick(x: number, y: number): void;
  fire(down: boolean): void;
  botScreen(name: string): [number, number] | null;
  reset(): void;
}
const apiState = state as ProtoApi['state'];
Object.defineProperty(apiState, 'camYaw', { get: () => camYaw });
Object.defineProperty(apiState, 'playerPos', { get: () => [player.pos.x, player.pos.y, player.pos.z] });
Object.defineProperty(apiState, 'bots', { get: () => bots.map((b) => ({ name: b.name, x: b.pos.x, z: b.pos.z, alive: b.alive })) });
(window as unknown as { proto: ProtoApi }).proto = {
  state: apiState,
  setVariant,
  stick: setStick,
  fire(down) { if (down) { if (state.cooldown <= 0 && !state.over) { state.charging = true; state.charge = 0; } } else if (state.charging) { state.charging = false; shoot(); } },
  /** Position écran (px CSS) du torse d'un bot — pour les tests de tap. */
  botScreen(name: string): [number, number] | null {
    const b = bots.find((x) => x.name === name && x.alive);
    if (!b) return null;
    const v = _d.copy(b.pos).setY(TUNING.chest).project(camera);
    return [(v.x + 1) * innerWidth / 2, (1 - v.y) * innerHeight / 2];
  },
  reset,
};
