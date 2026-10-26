// L'objet en main : sticker de l'arme choisie dans la main droite (handslot.r), ≈ 0,5 m, qui change avec l'arme.
// Pendant la charge (`charge` 0..1 de l'état du joueur) : tremble et luit de plus en plus. Blaster : recul, éclair
// de bouche, douilles. Grenade, throwable, bouclier : la main est vide tant que l'arme lancée recharge, puis
// l'objet y revient d'un coup (pop). Suit la main par position/orientation MONDE : indépendant de l'échelle du rig.
import * as THREE from 'three';
import { palette } from '../../art/tokens.js';
import type { Ctx, PlayerId, Weapon } from '../../core/types';
import { getRuntime } from '../../gameplay/runtime';
import { registry } from '../registry';
import { excludeFromOcclusion } from '../registry';
import { WEAPON_FX } from './tokens';
import { lookOf } from './physics';
import { tipLength } from './grip';
import { releaseWeaponModel, takeWeaponModel, type WeaponModel } from './visual';
import { squashScale } from './spring';

interface Held {
  model: WeaponModel | null;
  weaponId: string;
  stowed: boolean;
  pop: number;
  power: number;
  /** Taille réelle de l'objet (m), bornée pour rester lisible. */
  size: number;
  kick: number;
  flash: THREE.Sprite;
  flashT: number;
  aim: THREE.Vector3;
}

interface Casing { active: boolean; t: number; pos: THREE.Vector3; vel: THREE.Vector3; rot: THREE.Euler; spin: THREE.Vector3; ground: number }

const _p = new THREE.Vector3();
const _q = new THREE.Quaternion();
const _qHold = new THREE.Quaternion();
const _eHold = new THREE.Euler();
const _s = new THREE.Vector3();
const _o = new THREE.Vector3();
const _m = new THREE.Matrix4();
const _c = new THREE.Color();
const UP = new THREE.Vector3(0, 1, 0);
// Orientation de l'objet dans la main (reprise de l'ancien affichage validé du lot LA, fighters/index.ts).
const HOLD_ROT = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, -Math.PI / 2));
const HOLD_OFFSET = new THREE.Vector3(0, 0.06, 0.08);

function starTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d')!;
  g.translate(64, 64);
  g.beginPath();
  for (let i = 0; i < 16; i++) {
    const r = i % 2 ? 22 : 62;
    const a = (i / 16) * Math.PI * 2;
    g.lineTo(Math.cos(a) * r, Math.sin(a) * r);
  }
  g.closePath();
  g.fillStyle = '#ffffff';
  g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function installHands(ctx: Ctx) {
  const { scene } = ctx.three;
  const root = new THREE.Group();
  root.name = 'latk-main';
  scene.add(root);
  excludeFromOcclusion(root);
  const star = starTexture();

  const held: [Held, Held] = [0, 1].map(() => {
    const flash = new THREE.Sprite(new THREE.SpriteMaterial({ map: star, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    flash.visible = false; flash.raycast = () => {};
    root.add(flash);
    return { model: null, weaponId: '', stowed: false, pop: 1, power: 0, size: 0.5, kick: 0, flash, flashT: 1, aim: new THREE.Vector3(1, 0, 0) };
  }) as [Held, Held];

  // Douilles colorées : petites boîtes qui sautent de la main et rebondissent.
  const casingN = WEAPON_FX.tir.douilles;
  const casingMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(0.05, 0.05, 0.11), new THREE.MeshToonMaterial({ color: '#ffffff' }), casingN);
  casingMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  casingMesh.frustumCulled = false;
  casingMesh.raycast = () => {};
  root.add(casingMesh);
  const casings: Casing[] = Array.from({ length: casingN }, () => ({ active: false, t: 0, pos: new THREE.Vector3(), vel: new THREE.Vector3(), rot: new THREE.Euler(), spin: new THREE.Vector3(), ground: 0 }));
  for (let i = 0; i < casingN; i++) { casingMesh.setColorAt(i, _c.set('#ffffff')); casingMesh.setMatrixAt(i, _m.makeScale(0, 0, 0)); }

  function selected(p: PlayerId): Weapon | undefined {
    const ps = ctx.state.players[p];
    return ps.weapons[ps.selected];
  }

  /** Position et orientation monde de la main (ou repli devant le perso). */
  function handFrame(p: PlayerId, pos: THREE.Vector3, quat: THREE.Quaternion, cat?: Weapon['category']): boolean {
    // Fiche #31 : catégorie à main gauche (bouclier) → handslot.l ; sinon .r. Repli : le slot enregistré.
    const slot = cat && WEAPON_FX.hand[cat] === 'l' && registry.handSlotsL[p] ? registry.handSlotsL[p] : registry.handSlots[p];
    if (slot && slot.parent) {
      slot.getWorldPosition(pos);
      slot.getWorldQuaternion(quat);
      slot.getWorldScale(_s);
      _o.copy(HOLD_OFFSET).multiplyScalar(_s.x).applyQuaternion(quat);
      pos.add(_o);
      quat.multiply(HOLD_ROT);
      return true;
    }
    const fighter = registry.fighterRoots[p];
    if (!fighter) return false;
    fighter.getWorldPosition(pos);
    fighter.getWorldQuaternion(quat);
    _o.set(-0.35, 1.0, 0.3).applyQuaternion(quat);
    pos.add(_o);
    return true;
  }

  function rebuild(p: PlayerId): void {
    const h = held[p];
    if (h.model) releaseWeaponModel(h.model); // rangé, resservi à la prochaine prise du même objet
    h.model = null;
    const w = selected(p);
    h.weaponId = w?.id ?? '';
    if (!w) return;
    h.model = takeWeaponModel(w);
    h.size = (w.model3d && WEAPON_FX.sizeByModel[w.model3d]) || lookOf(w).size;
    root.add(h.model.root);
    h.pop = 0;
    h.model.spring.kick(WEAPON_FX.spring.pop);
  }

  /** Lancé ou posé, l'objet a quitté la main : elle reste vide tant que l'arme recharge (temps réel). */
  function thrownAway(p: PlayerId): boolean {
    const ps = ctx.state.players[p];
    const w = ps.weapons[ps.selected];
    // Fiche #31 : une catégorie « tenue » ne quitte jamais la main (cooldown = simple réarmement).
    if (!w || w.category === 'blaster' || WEAPON_FX.tenu[w.category]) return false;
    return (ps.cooldowns?.[ps.selected] ?? 0) > 0;
  }

  ctx.bus.on('match:start', () => { for (const p of [0, 1] as const) held[p].weaponId = '#'; });
  ctx.bus.on('weapon:pick', ({ player }) => { held[player].weaponId = '#'; });
  ctx.bus.on('respawn', ({ player }) => { held[player].pop = 0; });
  ctx.bus.on('aim:update', ({ player, power }) => {
    held[player].power = getRuntime()?.players?.[player]?.charging ? power : 0;
  });
  ctx.bus.on('fire', ({ player, dir }) => {
    const h = held[player];
    h.power = 0;
    h.aim.set(dir[0], dir[1], dir[2]).normalize();
    h.model?.spring.kick(WEAPON_FX.spring.tir); // recul cartoon : l'objet en main s'écrase un instant
    h.model?.playClip('fire');
  });
  // Choc encaissé en garde : le bouclier s'écrase (squash), son clip `squeeze` si le glb en a un.
  ctx.bus.on('block', ({ player }) => {
    held[player].model?.spring.kick(WEAPON_FX.spring.parade);
    held[player].model?.playClip('impact');
  });
  ctx.bus.on('weapon:pick', ({ player }) => {
    held[player].model?.spring.kick(WEAPON_FX.spring.pop);
  });

  function handPos(p: PlayerId, muzzle: boolean): THREE.Vector3 | null {
    const h = held[p];
    if (!h.model || !h.model.root.visible) {
      if (!handFrame(p, _p, _q, held[p].model?.weapon.category)) return null;
      return _p.clone();
    }
    const out = h.model.root.position.clone();
    if (muzzle) out.addScaledVector(h.aim, h.size * tipLength(h.model.grip)); // bout du canon depuis le grip
    return out;
  }

  function shot(p: PlayerId, weapon: Weapon): void {
    const h = held[p];
    h.kick = 1;
    h.flashT = 0;
    const tip = handPos(p, true);
    if (tip) {
      h.flash.position.copy(tip);
      (h.flash.material as THREE.SpriteMaterial).color.set(palette.lumiere).lerp(_c.set(weapon.palette[0]), 0.35);
      (h.flash.material as THREE.SpriteMaterial).rotation = Math.random() * Math.PI;
      // Douille : éjectée sur le côté, vers le haut.
      const c = casings.find((x) => !x.active) ?? casings[0];
      const i = casings.indexOf(c);
      const side = new THREE.Vector3().crossVectors(h.aim, UP).normalize();
      c.active = true; c.t = 0;
      c.pos.copy(tip).addScaledVector(h.aim, -0.3);
      c.vel.copy(side).multiplyScalar(1.6 + Math.random()).addScaledVector(UP, 2.6 + Math.random()).addScaledVector(h.aim, -0.6);
      c.rot.set(Math.random() * 3, Math.random() * 3, 0);
      c.spin.set(12 + Math.random() * 8, 6, 9);
      c.ground = ctx.state.players[p].pos[1];
      casingMesh.setColorAt(i, _c.set(weapon.palette[casings.indexOf(c) % 2]));
      if (casingMesh.instanceColor) casingMesh.instanceColor.needsUpdate = true;
    }
  }

  function update(dt: number, real: number): void {
    const t = performance.now() / 1000;
    for (const p of [0, 1] as const) {
      const h = held[p];
      const w = selected(p);
      if ((w?.id ?? '') !== h.weaponId) rebuild(p);
      const m = h.model;
      if (!m) continue;
      const rt = getRuntime()?.players?.[p];
      const fighter = registry.fighterRoots[p];
      const alive = !rt?.dead && !!fighter && fighter.visible && fighter.scale.x > 0.2;
      const ok = alive && handFrame(p, _p, _q, m.weapon.category);
      const stowed = thrownAway(p);
      if (h.stowed && !stowed) { h.pop = 0; m.spring.kick(WEAPON_FX.spring.pop); } // rechargée : l'objet revient en main
      h.stowed = stowed;
      m.root.visible = ok && !stowed;
      if (!m.root.visible) continue;
      // Fiche #30 : un modèle avec nœud `grip` (vrai 3D) n'est pas un billboard — il suit la main avec sa
      // rotation de tenue par catégorie (`glbHold`), au lieu de HOLD_ROT pensé pour les stickers.
      // Visée verrouillée : le canon regarde l'adversaire (servie aux règles d'orientation `aim`/`aimFace`).
      const me = ctx.state.players[p].pos, them = ctx.state.players[p === 0 ? 1 : 0].pos;
      h.aim.set(them[0] - me[0], 0, them[2] - me[2]);
      if (h.aim.lengthSq() < 1e-6) h.aim.set(1, 0, 0);
      h.aim.normalize();
      if (m.hasGripNode) {
        // Fiche #31 : convention KayKit — le modèle suit le handslot (os animé) avec une pose locale
        // fixe `slotPose`, exactement comme les armes intégrées au rig (1H_Sword / Round_Shield).
        const slot = (WEAPON_FX.hand[m.weapon.category] === 'l' ? registry.handSlotsL : registry.handSlots)[p];
        if (slot?.parent) {
          slot.getWorldPosition(_p);
          slot.getWorldQuaternion(_q);
          slot.getWorldScale(_s);
          const cat = m.weapon.category;
          const rule = ctx.state.players[p].blocking && cat === 'shield' ? WEAPON_FX.orient.shieldGuard
            : WEAPON_FX.orient[cat as keyof typeof WEAPON_FX.orient] ?? 'slot';
          if (rule === 'aim') {
            // +X modèle (canon) = visée horizontale, +Y = haut monde : canon toujours vers la cible.
            _m.makeBasis(h.aim, UP, _o.crossVectors(h.aim, UP).normalize());
            _q.setFromRotationMatrix(_m);
          } else if (rule === 'aimFace') {
            // +Z modèle (face/intérieur du bol) = visée, +Y = haut monde : le bouclier se dresse face à l'ennemi.
            // `slotPoseGuard.pos` (repère slot) centre le bol sur le buste, la poignée reste au poing.
            const gp = WEAPON_FX.slotPoseGuard[cat].pos;
            _o.set(gp[0], gp[1], gp[2]).multiply(_s).applyQuaternion(_q);
            _p.add(_o);
            _m.makeBasis(_o.crossVectors(UP, h.aim).normalize(), UP, h.aim);
            _q.setFromRotationMatrix(_m);
          }
          const fix = WEAPON_FX.rotFix[m.weapon.model3d ?? ''];
          if ((rule === 'aim' || rule === 'aimFace') && fix) _q.multiply(_qHold.setFromEuler(_eHold.set(fix[0], fix[1], fix[2])));
          if (rule !== 'aim' && rule !== 'aimFace') {
            const pose = WEAPON_FX.poseByModel[m.weapon.model3d ?? ''] ?? WEAPON_FX.slotPose[cat];
            _o.set(pose.pos[0], pose.pos[1], pose.pos[2]).multiply(_s).applyQuaternion(_q);
            _p.add(_o);
            _q.multiply(_qHold.setFromEuler(_eHold.set(pose.rot[0], pose.rot[1], pose.rot[2])));
          }
        }
      }
      // Fiche #30 : l'objet est TENU — son point de préhension (grip) reste dans la main, plus de décalage latéral.
      h.pop = Math.min(1, h.pop + real * 1000 / WEAPON_FX.main.pop);
      const pop = h.pop < 1 ? 1 + 0.25 * Math.sin(h.pop * Math.PI) : 1;
      // Charge : tremble et luit. Temps réel : `charge` (0..1) dans l'état du joueur ; sinon charge du tour.
      const live = (ctx.state.players[p] as { charge?: number }).charge;
      const k = typeof live === 'number' ? Math.max(0, Math.min(1, live)) : rt?.charging ? h.power : 0;
      // Lueur qui pulse (la texture de l'objet reste lisible entre deux pulsations).
      m.glow(palette.lumiere, k * WEAPON_FX.main.lueur * (0.55 + 0.45 * Math.sin(t * 18)));
      const amp = WEAPON_FX.main.tremble * k;
      if (amp > 0) _p.add(_o.set(Math.sin(t * 91) * amp, Math.sin(t * 77 + 1) * amp, Math.cos(t * 83) * amp));
      // Recul du blaster : l'objet part en arrière le long de la visée et se cabre.
      h.kick = Math.max(0, h.kick - real * 9);
      if (h.kick > 0) {
        _p.addScaledVector(h.aim, -WEAPON_FX.tir.recul * h.kick);
        _q.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3().crossVectors(h.aim, UP).normalize(), -WEAPON_FX.tir.reculAngle * h.kick));
      }
      m.root.position.copy(_p);
      m.root.quaternion.copy(_q);
      const sq = squashScale(m.spring.step(real, WEAPON_FX.spring.raideur, WEAPON_FX.spring.amorti));
      m.updateMixer(real);
      m.root.scale.set(h.size * pop * (1 + 0.12 * k) * sq[0], h.size * pop * (1 + 0.12 * k) * sq[1], h.size * pop * (1 + 0.12 * k) * sq[2]);
      // Éclair de bouche : 70 ms.
      h.flashT += real;
      const fu = h.flashT / 0.07;
      h.flash.visible = fu < 1;
      if (h.flash.visible) h.flash.scale.setScalar(WEAPON_FX.tir.eclair * (1 - fu * 0.6));
    }
    // Douilles
    for (let i = 0; i < casings.length; i++) {
      const c = casings[i];
      if (!c.active) continue;
      c.t += dt;
      if (c.t > 1.6) { c.active = false; casingMesh.setMatrixAt(i, _m.makeScale(0, 0, 0)); continue; }
      c.vel.y -= 14 * dt;
      c.pos.addScaledVector(c.vel, dt);
      if (c.pos.y < c.ground + 0.03 && c.vel.y < 0) { c.pos.y = c.ground + 0.03; c.vel.y *= -0.4; c.vel.x *= 0.5; c.vel.z *= 0.5; c.spin.multiplyScalar(0.4); }
      c.rot.x += c.spin.x * dt; c.rot.y += c.spin.y * dt; c.rot.z += c.spin.z * dt;
      const s = c.t > 1.3 ? (1.6 - c.t) / 0.3 : 1;
      _m.compose(c.pos, _q.setFromEuler(c.rot), _s.setScalar(s));
      casingMesh.setMatrixAt(i, _m);
    }
    casingMesh.instanceMatrix.needsUpdate = true;
  }

  // Lot LE2E : un sticker vu par la tranche est invisible (la chaise en main ne se voyait pas). Avant chaque vue, l'objet
  // tenu se tourne debout vers la caméra de cette vue : chacun voit sa FACE, dans sa vue comme dans celle de l'adversaire.
  const _cam = new THREE.Vector3();
  ctx.three.onBeforeView((view) => {
    for (const p of [0, 1] as const) {
      const m = held[p].model;
      if (!m || !m.root.visible || m.hasGripNode) continue; // les vrais modèles 3D gardent leur orientation de tenue
      view.camera.getWorldPosition(_cam);
      _cam.y = m.root.position.y;
      m.root.lookAt(_cam);
    }
  });

  return { update, handPos, shot };
}
