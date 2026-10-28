// Tests de fond360_generer.mjs : AUCUN reseau (fetch est remplace par un faux), AUCUNE vraie cle (fausse cle sk-TEST-NE-PAS-AFFICHER), dossiers temporaires.
//   node --test tools/maps-blender/fond360_generer.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { run, PLAFOND, reserver, lireCompteur, lireChampEnv, verifierTaille, encoderPng, decoderPng, decalerMoitie, masqueBandeCentrale, tailleDuPng, repoRoot, masquer } from './fond360_generer.mjs';

const FAUSSE = 'sk-TEST-NE-PAS-AFFICHER';
const png1 = encoderPng(1, 1, Buffer.from([10, 20, 30, 255]));
function tmp() { return fs.mkdtempSync(path.join(os.tmpdir(), 'f360-')); }
function lireTout(dir) { let s = ''; for (const f of fs.readdirSync(dir, { recursive: true })) { const p = path.join(dir, f); if (fs.statSync(p).isFile()) s += '\n' + fs.readFileSync(p).toString('latin1'); } return s; }
function fauxFetch(reponse) {
  const appels = []; const f = async (url, init) => { appels.push({ url, init }); return reponse(url, init, appels.length); }; f.appels = appels; return f;
}
const ok = (png = png1) => async () => ({ ok: true, status: 200, text: async () => JSON.stringify({ data: [{ b64_json: png.toString('base64') }], usage: { total_tokens: 123, input_tokens: 23, output_tokens: 100 } }) });
async function lancer(argv, { env = { OPENAI_API_KEY: FAUSSE }, fetch, total = 0, candidatsEnv = [] } = {}) {
  const dir = tmp(); const compteur = path.join(dir, 'captures', 'fond360-compteur.json');
  if (total) { fs.mkdirSync(path.dirname(compteur), { recursive: true }); fs.writeFileSync(compteur, JSON.stringify({ version: 1, plafond: PLAFOND, total, historique: [] })); }
  const sortie = []; const log = (...a) => sortie.push(a.join(' ')); const err = (...a) => sortie.push(a.join(' '));
  const code = await run(argv, { env, fetch: fetch ?? (async () => { throw new Error('RESEAU INTERDIT'); }), compteur, sortie: path.join(dir, 'captures', 'fond360-brut'), candidatsEnv, racinePrompts: repoRoot(), log, err, now: () => new Date(2026, 9, 28, 10, 15, 0) });
  return { code, dir, compteur, sortie: sortie.join('\n') };
}
const total = (f) => lireCompteur(f).total;

test('plafond : compteur a 39 -> une image passe, la 41e est refusee sans appel reseau', async () => {
  const f = fauxFetch(ok()); const a = await lancer(['--prompt', 'c3'], { fetch: f, total: 39 });
  assert.equal(a.code, 0); assert.equal(f.appels.length, 1); assert.equal(total(a.compteur), 40);
  // meme dossier, compteur a 40 : refus
  const log = []; const code = await run(['--prompt', 'c3'], { env: { OPENAI_API_KEY: FAUSSE }, fetch: f, compteur: a.compteur, sortie: path.join(a.dir, 'x'), candidatsEnv: [], racinePrompts: repoRoot(), log: (...x) => log.push(x.join(' ')), err: (...x) => log.push(x.join(' ')) });
  assert.equal(code, 2); assert.equal(f.appels.length, 1, 'aucun appel supplementaire'); assert.equal(total(a.compteur), 40); assert.match(log.join('\n'), /Refus : plafond de 40 images/);
});
test('plafond : compteur a 40 refuse meme --n 1 ; a 38 refuse --n 3 sans rien envoyer ni compter', async () => {
  const f = fauxFetch(ok()); const a = await lancer(['--prompt', 'c3'], { fetch: f, total: 40 }); assert.equal(a.code, 2); assert.equal(f.appels.length, 0); assert.equal(total(a.compteur), 40);
  const b = await lancer(['--prompt', 'c3', '--n', '3'], { fetch: f, total: 38 }); assert.equal(b.code, 2); assert.equal(f.appels.length, 0); assert.equal(total(b.compteur), 38); assert.match(b.sortie, /Il reste 2 image/);
});
test('plafond : simulation 0 -> 40 images une par une, la 41e refusee', () => {
  const dir = tmp(); const f = path.join(dir, 'c.json');
  for (let i = 1; i <= 40; i++) assert.equal(reserver(f, 1, { prompt: 'x' }).total, i);
  assert.throws(() => reserver(f, 1, { prompt: 'x' }), /plafond de 40 images atteint/); assert.equal(lireCompteur(f).total, 40);
});
test('une image a la fois, compteur incremente AVANT l\'appel, aucune nouvelle tentative apres une erreur', async () => {
  const vus = []; const f = fauxFetch(async (url, init, k) => { vus.push(total(compteurChemin)); return { ok: false, status: 500, text: async () => JSON.stringify({ error: { message: 'boom ' + FAUSSE, type: 'server_error', code: 'x' } }) }; });
  const dir = tmp(); const compteurChemin = path.join(dir, 'c.json'); const sortie = [];
  const code = await run(['--prompt', 'c3', '--n', '3'], { env: { OPENAI_API_KEY: FAUSSE }, fetch: f, compteur: compteurChemin, sortie: path.join(dir, 'o'), candidatsEnv: [], racinePrompts: repoRoot(), log: (...a) => sortie.push(a.join(' ')), err: (...a) => sortie.push(a.join(' ')) });
  assert.equal(code, 4); assert.equal(f.appels.length, 1, 'pas de nouvelle tentative, la boucle s\'arrete'); assert.deepEqual(vus, [1], 'le compteur valait deja 1 pendant l\'appel'); assert.equal(total(compteurChemin), 1);
  assert.ok(!sortie.join('\n').includes(FAUSSE) && !sortie.join('\n').includes('sk-TEST'), 'la cle ne doit pas sortir meme quand l\'API la renvoie dans son message');
});
test('la cle n\'apparait nulle part : sorties, .json, compteur, fichiers ecrits', async () => {
  const f = fauxFetch(ok()); const a = await lancer(['--prompt', 'c3', '--n', '2'], { fetch: f });
  assert.equal(a.code, 0); assert.equal(f.appels.length, 2); assert.equal(total(a.compteur), 2);
  const tout = a.sortie + lireTout(a.dir); assert.ok(!tout.includes(FAUSSE) && !tout.includes('sk-TEST') && !tout.includes('TEST-NE-PAS'), 'cle trouvee dans une sortie');
  const h = f.appels[0].init.headers; assert.equal(h.Authorization, 'Bearer ' + FAUSSE, 'la cle part bien dans l\'en-tete (et seulement la)');
  const js = fs.readdirSync(path.join(a.dir, 'captures', 'fond360-brut')).filter((n) => n.endsWith('.json')); assert.equal(js.length, 2);
  const m = JSON.parse(fs.readFileSync(path.join(a.dir, 'captures', 'fond360-brut', js[0]), 'utf8'));
  assert.equal(m.modele, 'gpt-image-2.5'); assert.equal(m.taille_demandee, '3072x1024'); assert.equal(m.qualite, 'high'); assert.deepEqual(m.usage, { total_tokens: 123, input_tokens: 23, output_tokens: 100 }); assert.deepEqual(m.taille_reelle, { largeur: 1, hauteur: 1 });
  assert.ok(m.avertissements.some((x) => /taille reelle 1x1/.test(x))); assert.match(js[0], /^c3-\d-20261028-101500\.json$/);
});
test('masquer : filtre la cle exacte et tout motif sk-', () => {
  const s = masquer(`Incorrect API key provided: ${FAUSSE}. You can find it: sk-proj-****abcd`, FAUSSE); assert.ok(!s.includes('sk-') && !s.includes('TEST'));
});
test('dry-run : aucun appel, aucune ecriture, compteur inchange, affiche prompt/taille/modele/options', async () => {
  const f = fauxFetch(async () => { throw new Error('RESEAU INTERDIT'); }); const a = await lancer(['--prompt', 'c3', '--dry-run', '--quality', 'medium'], { fetch: f, total: 7, env: {} });
  assert.equal(a.code, 0); assert.equal(f.appels.length, 0); assert.equal(total(a.compteur), 7); assert.ok(!fs.existsSync(path.join(a.dir, 'captures', 'fond360-brut')));
  for (const s of ['DRY-RUN', 'gpt-image-2.5', '3072x1024', 'medium', '7/40', 'il reste 33', 'prompt envoye', 'non verifiee en dry-run']) assert.ok(a.sortie.includes(s), 'manque : ' + s);
});
test('modele : defaut, variable OPENAI_IMAGE_MODEL, puis --model', async () => {
  const mod = async (env, extra = []) => (await lancer(['--prompt', 'c3', '--dry-run', ...extra], { env })).sortie.match(/modele\s+: (.+)/)[1];
  assert.equal(await mod({}), 'gpt-image-2.5'); assert.equal(await mod({ OPENAI_IMAGE_MODEL: 'mon-modele' }), 'mon-modele'); assert.equal(await mod({ OPENAI_IMAGE_MODEL: 'mon-modele' }, ['--model', 'autre']), 'autre');
});
test('cle dans un .env : seul le champ OPENAI_API_KEY est lu et utilise', async () => {
  const d = tmp(); const envf = path.join(d, '.env'); fs.writeFileSync(envf, 'AUTRE_SECRET=zzz-ne-pas-lire\nOPENAI_API_KEY="' + FAUSSE + '"\nENCORE=yyy\n');
  assert.equal(lireChampEnv(envf, 'OPENAI_API_KEY'), FAUSSE); assert.equal(lireChampEnv(envf, 'ABSENT'), null);
  const f = fauxFetch(ok()); const a = await lancer(['--prompt', 'c3'], { env: {}, fetch: f, candidatsEnv: [path.join(d, 'inexistant', '.env'), envf] });
  assert.equal(a.code, 0); assert.equal(f.appels[0].init.headers.Authorization, 'Bearer ' + FAUSSE);
  const tout = a.sortie + lireTout(a.dir); for (const s of [FAUSSE, 'zzz-ne-pas-lire', 'yyy', 'sk-TEST']) assert.ok(!tout.includes(s), 'sortie contient ' + s);
  const sans = await lancer(['--prompt', 'c3'], { env: {}, fetch: fauxFetch(ok()), candidatsEnv: [] }); assert.equal(sans.code, 3); assert.equal(total(sans.compteur), 0, 'sans cle : rien n\'est compte');
});
test('verifierTaille : contraintes de R-L', () => {
  assert.ok(verifierTaille('3072x1024').ok); assert.ok(verifierTaille('2048x1024').ok); assert.ok(verifierTaille('1536x1024').ok);
  for (const s of ['4000x1000', '3200x1008', '800x800', '1000x1001', '1024', '3856x1280']) assert.ok(!verifierTaille(s).ok, s);
  assert.ok(verifierTaille('3840x1280').avert.length === 1, 'au-dela de 2560x1440 : experimental');
});
test('PNG : aller-retour, decalage de 50 %, masque a bande centrale transparente', () => {
  const w = 64, h = 8, px = Buffer.alloc(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { px.set([x * 4, y * 30, 7, 255], (y * w + x) * 4); }
  const buf = encoderPng(w, h, px); assert.deepEqual(tailleDuPng(buf), { largeur: w, hauteur: h }); const d = decoderPng(buf); assert.ok(d.rgba.equals(px));
  const s = decalerMoitie(d); assert.equal(s.rgba[(0 * w + 0) * 4], 32 * 4, 'colonne 0 de la sortie = colonne 32 de l\'entree'); assert.equal(s.rgba[(0 * w + 32) * 4], 0);
  const back = decalerMoitie(s); assert.ok(back.rgba.equals(px), 'deux decalages de w/2 = identite pour une largeur paire');
  const m = masqueBandeCentrale(w, h, 0.25); const [a, b] = m.bande; assert.equal(b - a, 16); assert.equal(m.rgba[(0 * w + a) * 4 + 3], 0); assert.equal(m.rgba[(0 * w + a - 1) * 4 + 3], 255); assert.equal(m.rgba[(0 * w + b) * 4 + 3], 255);
});
test('shift-fix : envoi a edits avec image decalee + masque, reponse entiere enregistree a cote, aucun reseau reel', async () => {
  const w = 96, h = 32, px = Buffer.alloc(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) px.set([x * 2, y * 5, 99, 255], (y * w + x) * 4);
  const d0 = tmp(); const orig = path.join(d0, 'c3-1-20261028-101500.png'); fs.writeFileSync(orig, encoderPng(w, h, px));
  const dry = await lancer(['--shift-fix', orig, '--dry-run'], { env: {} }); assert.equal(dry.code, 0); assert.match(dry.sortie, /96x32/); assert.match(dry.sortie, /bande centrale/);
  let corps; const f = fauxFetch(async (url, init) => { corps = init.body; return ok(encoderPng(w, h, px))(); });
  const a = await lancer(['--shift-fix', orig, '--size', '3072x1024'], { fetch: f });
  assert.equal(a.code, 0); assert.equal(f.appels.length, 1); assert.match(f.appels[0].url, /\/v1\/images\/edits$/); assert.equal(corps.get('model'), 'gpt-image-2.5'); assert.equal(corps.get('n'), '1');
  const img = corps.get('image[]'); const mask = corps.get('mask'); assert.ok(img && mask);
  const sent = decoderPng(Buffer.from(await img.arrayBuffer())); assert.ok(sent.rgba.equals(decalerMoitie({ w, h, rgba: px }).rgba), 'image envoyee = original decale de 50 %');
  const mk = decoderPng(Buffer.from(await mask.arrayBuffer())); const mid = Math.floor(w / 2); assert.equal(mk.rgba[(0 * w + mid) * 4 + 3], 0); assert.equal(mk.rgba[3], 255);
  const dir = path.join(a.dir, 'captures', 'fond360-brut'); const noms = fs.readdirSync(dir); assert.ok(noms.some((n) => /-shiftfix-20261028-101500-1-reponse\.png$/.test(n))); const js = JSON.parse(fs.readFileSync(path.join(dir, noms.find((n) => n.endsWith('.json'))), 'utf8')); assert.equal(js.reponse_entiere, true); assert.ok(!(a.sortie + lireTout(a.dir)).includes('sk-TEST'));
});
test('options : erreurs claires, rien n\'est compte', async () => {
  for (const argv of [['--prompt', 'c3', '--size', '5000x1000'], ['--prompt', 'zz'], ['--prompt', 'c3', '--n', '0'], ['--prompt', 'c3', '--quality', 'ultra'], ['--prompt', 'c3', '--ref', '/inexistant.png'], ['--bidon'], ['--prompt', 'c3', '--shift-fix', 'x.png', '--ref', 'y.png']]) {
    const f = fauxFetch(ok()); const a = await lancer(argv, { fetch: f }); assert.equal(a.code, 1, argv.join(' ')); assert.equal(f.appels.length, 0); assert.equal(total(a.compteur), 0);
  }
});
test('prompts : sans image de reference la phrase « attached image » est retiree, avec --ref elle reste', async () => {
  const sans = await lancer(['--prompt', 'b2', '--dry-run'], { env: {} }); const avec = await lancer(['--prompt', 'b2', '--ref', path.join(repoRoot(), 'reports/arenes-v1/fond360/pano/P_reference-3x2.png'), '--dry-run'], { env: {} });
  assert.ok(!/attached image/i.test(sans.sortie.split('prompt envoye')[1])); assert.match(sans.sortie, /do not draw the moon/i); assert.match(avec.sortie, /attached image/i);
});
