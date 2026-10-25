// Vérifie au navigateur, après élagage des packs et passage des voix en Opus, que les 3 maps se chargent
// sans aucune requête en erreur et qu'une réplique vocale se décode et se joue.
// Usage : node tools/poids/verifier-chargement.mjs [url]   (défaut http://localhost:5183, serveur déjà lancé)
import { chromium } from 'playwright';

const URL = process.argv[2] ?? 'http://localhost:5183';
const MAPS = ['archipel', 'galion', 'cuisine'];
const ASSET = /\.(gltf|glb|bin|png|jpg|webp|ogg|wav|json)(\?|$)/i;

const browser = await chromium.launch({
  headless: true,
  args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--autoplay-policy=no-user-gesture-required'],
});
const erreurs = [];
const voix = [];
let total = 0;
const bilan = {};

for (const map of MAPS) {
  const page = await (await browser.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  const errMap = [];
  page.on('console', (m) => { if (m.type() === 'error') errMap.push(`console.error ${m.text()}`); });
  page.on('pageerror', (e) => errMap.push(`pageerror ${String(e).slice(0, 300)}`));
  page.on('requestfailed', (r) => errMap.push(`requestfailed ${r.url()} ${r.failure()?.errorText ?? ''}`));
  page.on('response', (r) => {
    const u = r.url();
    if (!ASSET.test(u)) return;
    total++;
    const type = r.headers()['content-type'] ?? '';
    if (r.status() >= 400) errMap.push(`http ${r.status()} ${u}`);
    // Repli SPA : un fichier absent renvoyé en index.html compte comme un 404.
    else if (type.includes('text/html')) errMap.push(`html-au-lieu-de-fichier ${u}`);
    if (/\/assets\/voices\/.+\.ogg/.test(u)) voix.push(`${r.status()} ${u.replace(URL, '')}`);
  });
  await page.goto(URL, { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.gameState, null, { timeout: 120000 });
  // Un geste utilisateur débloque l'audio, puis le match démarre (la réplique d'intro part alors).
  await page.mouse.click(5, 5);
  await page.evaluate((m) => window.gameHooks.startMatch({ map: m }), map);
  await page.waitForFunction(() => window.gameState?.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
  await page.waitForTimeout(6000);
  const phase = await page.evaluate(() => `${window.gameState?.phase} ${window.gameState?.mapId ?? ''}`);

  // Décodage effectif d'une réplique Opus du manifeste, puis lecture.
  const decode = await page.evaluate(async () => {
    const man = await (await fetch('/assets/voices/manifest.json')).json();
    const file = man.announcer.match_intro[0].file;
    const buf = await (await fetch('/assets/voices/' + file)).arrayBuffer();
    const ctx = new AudioContext();
    const audio = await ctx.decodeAudioData(buf);
    const src = ctx.createBufferSource();
    src.buffer = audio;
    src.connect(ctx.destination);
    src.start();
    await new Promise((r) => setTimeout(r, 300));
    src.stop();
    return { file, duree: +audio.duration.toFixed(2), canaux: audio.numberOfChannels, etat: ctx.state };
  }).catch((e) => ({ erreur: String(e) }));
  if (decode.erreur) errMap.push(`decodage ${decode.erreur}`);

  bilan[map] = { phase, erreurs: errMap.length, decode };
  erreurs.push(...errMap.map((e) => `[${map}] ${e}`));
  await page.context().close();
}
await browser.close();

console.log(`Requêtes d'assets observées : ${total}`);
for (const [m, b] of Object.entries(bilan)) console.log(`${m.padEnd(9)} phase=${b.phase.padEnd(16)} erreurs=${b.erreurs} decodage=${JSON.stringify(b.decode)}`);
console.log(`Voix .ogg chargées par le jeu (${voix.length}) :`);
for (const v of voix) console.log('  ' + v);
if (erreurs.length) {
  console.log(`ÉCHEC : ${erreurs.length} erreur(s)`);
  for (const e of erreurs) console.log('  ' + e);
  process.exit(1);
}
console.log('OK : aucune erreur 404, aucune erreur console, réplique Opus décodée et jouée.');
