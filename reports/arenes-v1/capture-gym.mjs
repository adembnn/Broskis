// Tests + captures du gymnase #13 (jalon 2 : visuel + éléments vivants). Vite sur 5194.
import { chromium, devices } from 'playwright';
import { mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = dirname(fileURLToPath(import.meta.url));
mkdirSync(join(DIR, 'captures'), { recursive: true });
const URL = 'http://localhost:5194/?map=gym';
const erreurs = [];
const log = (m) => console.log('TEST:', m);

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1600, height: 900 }, recordVideo: { dir: join(DIR, 'captures'), size: { width: 1280, height: 720 } } });
const p = await ctx.newPage();
p.on('console', (m) => { if (m.type() === 'error') erreurs.push(m.text()); });
p.on('pageerror', (e) => erreurs.push(String(e)));

await p.goto(URL);
await p.waitForFunction(() => window.gameHooks?.startMatch);
// Vue d'ensemble AVANT le combat : la caméra du titre/compte à rebours donne le plan large
await p.evaluate(() => window.gameHooks.startMatch({ map: 'gym', vsAI: true, seed: 7 }));
await p.waitForFunction(() => window.gameState?.phase === 'countdown' || window.gameState?.phase === 'fight', { timeout: 15000 });
await p.waitForTimeout(600);
await p.screenshot({ path: join(DIR, 'captures', 'gym-1-vue.png') });
await p.waitForFunction(() => window.gameState?.phase === 'fight', { timeout: 15000 });
log('combat lancé (phase fight)');

// --- Test 1 : panneau cassable -> tir dessus -> tombe et reste ---
const bb0 = await p.evaluate(() => window.__gymProp('backboard'));
await p.evaluate(() => window.__gymHit('backboard')); // simule l'impact d'un projectile (même chemin que knockable)
await p.waitForTimeout(1500);
const bb1 = await p.evaluate(() => window.__gymProp('backboard'));
log(`panneau: avant ${JSON.stringify(bb0)} -> après ${JSON.stringify(bb1)}`);
await p.screenshot({ path: join(DIR, 'captures', 'gym-4-panneau.png') });

// --- Test 2 : chaise knockable ---
const ch0 = await p.evaluate(() => window.__gymProp('chair_f1'));
await p.evaluate(() => window.__gymHit('chair_f1'));
await p.waitForTimeout(1200);
const ch1 = await p.evaluate(() => window.__gymProp('chair_f1'));
log(`chaise: ${JSON.stringify(ch0)} -> ${JSON.stringify(ch1)}`);

// --- Test 3 : pont des gradins (cycle forcé : le timing réel est celui du scheduler map-events,
// partagé et déjà éprouvé ; en headless le temps de jeu est ~50x plus lent que le mur) ---
await p.evaluate(() => { window.__fast = 15; }); // headless ~3 i/s : accélère l'horloge du pont
await p.evaluate(() => window.__gymWarn());
await p.waitForFunction(() => window.__gymBridge?.()?.state === 'warn');
await p.screenshot({ path: join(DIR, 'captures', 'gym-5-pont-alerte.png') });
// fighter posé dans la trajectoire du pont : le bord le pousse vers l'avant (carried, pas écrasé)
await p.evaluate(() => { const pl = window.gameState.players[0]; pl.pos = [0, 0.1, -5.2]; });
await p.evaluate(() => window.__gymGo());
await p.waitForFunction(() => window.__gymBridge?.()?.state === 'extend');
const zP1avant = await p.evaluate(() => window.gameState.players[0].pos[2]);
await p.waitForFunction(() => window.__gymBridge?.()?.state === 'hold', null, { timeout: 30000 });
const zP1apres = await p.evaluate(() => window.gameState.players[0].pos[2]);
await p.screenshot({ path: join(DIR, 'captures', 'gym-6-pont.png') });
const zHold = await p.evaluate(() => window.__gymBridge()?.z);
await p.waitForFunction(() => window.__gymBridge?.()?.state === 'idle', null, { timeout: 60000 });
await p.evaluate(() => { window.__fast = 1; });
log(`pont: cycle complet, z verrou=${zHold}; P1 porté z ${zP1avant} -> ${zP1apres}`);
// le panneau tombé est toujours dans le ring ~20 s plus tard
const bb2 = await p.evaluate(() => window.__gymProp('backboard'));
log(`panneau encore là: ${JSON.stringify(bb2)}`);

// --- Test 4 : porté, pas écrasé — P1 poussé sur la lame avant extension ---
await p.evaluate(() => { window.__fast = 15; window.__gymWarn(); });
await p.evaluate(async () => {
  const h = window.gameHooks;
  // pousse P1 vers le sud du pit (trajectoire du pont) avec un effet physique
  window.__mapFx({ kind: 'push', player: 0, vel: [0, 0, -4] });
  await new Promise((r) => setTimeout(r, 400));
});
await p.evaluate(() => window.__gymGo());
await p.waitForFunction(() => window.__gymBridge?.()?.state === 'hold', null, { timeout: 60000 });
const carried = await p.evaluate(() => ({ y: window.gameState.players[0].pos[1], stocks: window.gameState.players[0].stocks }));
log(`porté: y=${carried.y.toFixed(2)} (attendu ~0.9 sur le pont), stocks=${carried.stocks}`);
await p.evaluate(() => { window.__fast = 1; });
await p.screenshot({ path: join(DIR, 'captures', 'gym-7-porte.png') });

// --- Test 5 : K.O. par chute dans le vide sanitaire ---
const stocks0 = await p.evaluate(() => window.gameState.players[1].stocks);
// P2 est poussé au-dessus du vide sanitaire nord ; dès qu'il survole le trou on applique 'drop'
// (chemin réel d'une éjection : survol du vide -> chute jusqu'à voidY -> perte de stock)
await p.evaluate(() => window.__mapFx({ kind: 'push', player: 1, vel: [0, 0, -4.5] })); // glissade hors du tablier dans le trou
await p.waitForTimeout(1200);
await p.evaluate(() => window.__mapFx({ kind: 'drop', player: 1 }));
await p.waitForTimeout(6000);
await p.waitForFunction(() => window.gameState.players[1].pos[1] < -4 || window.gameState.players[1].stocks < 2, null, { timeout: 15000 }).catch(() => null);
await p.waitForTimeout(3000);
const ko = await p.evaluate(() => ({ stocks: window.gameState.players[1].stocks, y: window.gameState.players[1].pos[1], pct: window.gameState.players[1].pct }));
log(`K.O. pit: stocks ${stocks0} -> ${ko.stocks}, y=${ko.y.toFixed(1)}`);

// --- Test 6 : nouveau match -> tout restauré (panneau, chaise, pont) ---
await p.evaluate(() => window.gameHooks.startMatch({ map: 'gym', vsAI: true, seed: 7 }));
await p.waitForFunction(() => window.gameState?.phase === 'fight', { timeout: 15000 });
const reset = await p.evaluate(() => ({ bb: window.__gymProp('backboard'), ch: window.__gymProp('chair_f1'), br: window.__gymBridge()?.state }));
log(`reset: panneau=${JSON.stringify(reset.bb)} chaise_dead=${reset.ch.dead} pont=${reset.br}`);

const st = await p.evaluate(() => window.gameState.players.map((pl) => pl.pos));
log(`positions finales: ${JSON.stringify(st)}`);

await p.close();
const video = await p.video()?.path().catch(() => null);
await ctx.close();

// --- Téléphone paysage ---
const p2 = await (await browser.newContext(devices['Pixel 7 landscape'])).newPage();
await p2.goto(URL);
await p2.waitForFunction(() => window.gameHooks?.startMatch);
await p2.evaluate(() => window.gameHooks.startMatch({ map: 'gym', vsAI: true, seed: 7 }));
await p2.waitForFunction(() => window.gameState?.phase === 'fight', { timeout: 15000 });
await p2.waitForTimeout(1500);
await p2.screenshot({ path: join(DIR, 'captures', 'gym-3-telephone.png') });
await p2.close();

await browser.close();
console.log(video ? `VIDEO: ${video}` : 'pas de vidéo');
console.log(erreurs.length ? `ERREURS:\n${erreurs.join('\n')}` : 'OK: zéro erreur console');
process.exit(erreurs.length ? 1 : 0);
