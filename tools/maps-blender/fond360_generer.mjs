#!/usr/bin/env node
// Fond 360 de la piscine : generation d'images par l'API OpenAI Images (node, sans dependance).
//
//   node tools/maps-blender/fond360_generer.mjs --prompt c3 --dry-run         (rien n'est envoye : prompt, taille, modele, compteur)
//   node tools/maps-blender/fond360_generer.mjs --prompt c3                   (UNE image : generations, texte -> image)
//   node tools/maps-blender/fond360_generer.mjs --prompt b1 --ref reports/arenes-v1/fond360/pano/P_reference-3x2.png     (edits : image de reference + prompt)
//   node tools/maps-blender/fond360_generer.mjs --shift-fix captures/fond360-brut/c3-1-20261028-101500.png              (raccord : decale de 50 %, l'API repare la bande centrale)
//   node tools/maps-blender/fond360_generer.mjs --liste-prompts
//
// Options : --prompt <c1..c6 | b1..b3 | 1..6 | fichier>   c = concepts-fond-6.md, b = brief-generation.md, un nombre seul = c<nombre>, un chemin = fichier texte ou .md (premier bloc ``` si present)
//           --prompt-file <fichier>  --prompt-text "<texte>"  (retouche conversationnelle : avec --ref)
//           --ref <image>  (envoi a /images/edits comme image de reference)   --shift-fix <png>  --shift-band 0.24 (largeur de la bande centrale, fraction de la largeur)
//           --n <1..40>  --size <LxH>  --quality <low|medium|high|auto>  --model <nom>  --out <dossier>  --dry-run
// Defauts : modele gpt-image-2.5 (variable OPENAI_IMAGE_MODEL, puis --model) ; taille 3072x1024 (3:1, 3,1 Mpx ; repli 2048x1024) ; qualite high (R-L ne donne pas de reglage de qualite : choix par defaut du plus haut) ; sortie captures/fond360-brut.
// Contraintes de taille (R-L, developers.openai.com) : cotes multiples de 16, rapport maximal 3:1, cote maximal 3840, total de 655 360 a 8 294 400 pixels, au-dela de 2560x1440 « experimental ».
//
// PLAFOND DUR : 40 images au total, quelle que soit l'execution. Compteur persistant captures/fond360-compteur.json (dossier hors git du depot PRINCIPAL, commun a tous les worktrees),
// incremente AVANT chaque appel facturable (donc aussi quand l'appel echoue). Une image a la fois, aucune nouvelle tentative automatique. Refus au 41e.
// CLE : variable OPENAI_API_KEY, sinon le seul champ OPENAI_API_KEY lu dans un fichier .env (le script cherche lui-meme, aucun chemin en argument). Aucune autre variable n'est lue.
// La cle n'est jamais affichee (ni en entier, ni en prefixe), jamais ecrite (journaux, .json, erreurs) ; les en-tetes de requete ne sont jamais journalises ; toute erreur de l'API est filtree.
// PRIX : non invente. Le .json a cote de chaque image garde le champ `usage` renvoye par l'API (jetons) pour calculer le cout reel ; il est aussi affiche.
// Rien de visuel n'est retenu : les images brutes sont des candidats.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

export const PLAFOND = 40;
export const MODELE_DEFAUT = 'gpt-image-2.5';
export const TAILLE_DEFAUT = '3072x1024';
export const QUALITE_DEFAUT = 'high';
const HERE = path.dirname(fileURLToPath(import.meta.url));

// ------------------------------------------------------------------ racines, compteur
export function repoRoot() { return path.resolve(HERE, '..', '..'); }
/** Racine du depot PRINCIPAL (les worktrees partagent ainsi le meme compteur et le meme dossier de captures). */
export function mainRoot() {
  try {
    const out = execFileSync('git', ['rev-parse', '--git-common-dir'], { cwd: HERE, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    const abs = path.resolve(HERE, out);
    if (path.basename(abs) === '.git') return path.dirname(abs);
  } catch { /* pas de git : on retombe sur la racine du dossier */ }
  return repoRoot();
}
export function lireCompteur(file) {
  if (!fs.existsSync(file)) return { version: 1, plafond: PLAFOND, total: 0, historique: [] };
  let c;
  try { c = JSON.parse(fs.readFileSync(file, 'utf8')); } catch { throw new Error('compteur illisible : je refuse de generer tant qu\'il n\'est pas repare'); }
  if (!Number.isInteger(c.total) || c.total < 0) throw new Error('compteur invalide : je refuse de generer tant qu\'il n\'est pas repare');
  c.historique = Array.isArray(c.historique) ? c.historique : [];
  return c;
}
/** Reserve n images (ecrit le compteur AVANT l'appel). Retourne le compteur mis a jour ; leve une erreur au-dela du plafond. */
export function reserver(file, n, meta, now = new Date()) {
  const c = lireCompteur(file);
  if (c.total + n > PLAFOND) throw Object.assign(new Error(`plafond de ${PLAFOND} images atteint : ${c.total} deja comptees, il reste ${Math.max(0, PLAFOND - c.total)} image(s), ${n} demandee(s)`), { plafond: true });
  c.total += n; c.plafond = PLAFOND; c.historique.push({ date: now.toISOString(), n, ...meta });
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = file + '.tmp'; fs.writeFileSync(tmp, JSON.stringify(c, null, 1)); fs.renameSync(tmp, file);
  return c;
}

// ------------------------------------------------------------------ cle (jamais affichee)
export function lireChampEnv(file, champ) {
  let txt; try { txt = fs.readFileSync(file, 'utf8'); } catch { return null; }
  for (const ligne of txt.split(/\r?\n/)) {                 // on n'examine que les lignes de ce champ ; les autres valeurs ne sont ni gardees ni utilisees
    const m = ligne.match(new RegExp('^\\s*(?:export\\s+)?' + champ + '\\s*=\\s*(.*)$'));
    if (!m) continue;
    let v = m[1].trim(); if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) v = v.slice(1, -1);
    return v || null;
  }
  return null;
}
export function candidatsEnv(cwd = process.cwd()) {
  const rels = ['.env', '../.env', '../../.env', '../../../.env'];
  const out = [];
  for (const base of [repoRoot(), cwd]) for (const r of rels) out.push(path.resolve(base, r));
  out.push(path.resolve(mainRoot(), '.env'), 'C:\\Users\\Adem\\Broskis\\.env');
  return [...new Set(out)];
}
export function trouverCle(env, candidats) {
  if (env.OPENAI_API_KEY && env.OPENAI_API_KEY.trim()) return env.OPENAI_API_KEY.trim();
  for (const f of candidats) { const v = lireChampEnv(f, 'OPENAI_API_KEY'); if (v) return v; }
  return null;
}
export function masquer(texte, cle) {
  let s = String(texte ?? '');
  if (cle) s = s.split(cle).join('[cle masquee]');
  return s.replace(/sk-[A-Za-z0-9_\-*.]{3,}/g, '[cle masquee]');
}

// ------------------------------------------------------------------ taille
export function verifierTaille(size) {
  const m = /^(\d+)x(\d+)$/.exec(size || ''); const avert = [];
  if (!m) return { ok: false, erreur: `taille « ${size} » : format attendu LARGEURxHAUTEUR (ex. 3072x1024)` };
  const w = +m[1], h = +m[2];
  if (w % 16 || h % 16) return { ok: false, erreur: `taille ${size} : les deux cotes doivent etre des multiples de 16` };
  if (Math.max(w, h) > 3840) return { ok: false, erreur: `taille ${size} : cote maximal 3840` };
  if (Math.max(w, h) / Math.min(w, h) > 3.0001) return { ok: false, erreur: `taille ${size} : rapport maximal 3:1` };
  const px = w * h; if (px < 655360 || px > 8294400) return { ok: false, erreur: `taille ${size} : total de pixels entre 655 360 et 8 294 400 (ici ${px})` };
  if (px > 2560 * 1440) avert.push('au-dela de 2560x1440 : taille « experimental » selon OpenAI');
  return { ok: true, w, h, avert };
}

// ------------------------------------------------------------------ prompts
function blocsMd(texte, motif) {
  const lignes = texte.split(/\r?\n/); const out = {}; let etiquette = null; let dans = false; let buf = [];
  for (const l of lignes) {
    if (!dans) { const m = l.match(motif); if (m) etiquette = m[1]; }
    if (/^```/.test(l)) {
      if (!dans) { dans = true; buf = []; } else { dans = false; if (etiquette && !(etiquette in out)) out[etiquette] = buf.join('\n').trim(); etiquette = null; }
      continue;
    }
    if (dans) buf.push(l);
  }
  return out;
}
export function chargerPrompts(root) {
  const d = path.join(root, 'reports', 'arenes-v1', 'fond360'); const out = {};
  const c = path.join(d, 'concepts-fond-6.md'); if (fs.existsSync(c)) for (const [k, v] of Object.entries(blocsMd(fs.readFileSync(c, 'utf8'), /^##\s+(\d+)\s*·/))) out['c' + k] = v;
  const b = path.join(d, 'brief-generation.md'); if (fs.existsSync(b)) for (const [k, v] of Object.entries(blocsMd(fs.readFileSync(b, 'utf8'), /^\*\*Prompt\s+(\d+)/))) out['b' + k] = v;
  return out;
}
/** Sans image de reference, on retire la phrase « Use the attached image ... » (elle n'aurait pas de sens). */
export function adapterPrompt(texte, avecRef) {
  if (avecRef) return texte;
  let t = texte.replace(/Use the attached image only as a rough guide[^;.]*[;.]\s*(?:do not copy its 3D render look(?:\s+and)?\s*)?/i, '');
  t = t.replace(/^[.\s]+/, ''); return t.charAt(0).toUpperCase() + t.slice(1);
}
export const PROMPT_RACCORD = 'This wide panorama image repeats side by side horizontally, and it has been shifted by half of its width so that the old left/right seam now sits in the middle, inside the transparent band. Fill the transparent band so that the content flows continuously across it: continue the buildings, the sky color, the stars and the horizon line naturally from both sides, with the same flat 2D cartoon style, the same solid colors with two or three tones, the same thick dark navy outlines and the same palette. The horizon stays one perfectly straight horizontal line at the same height. Do not add text, letters, numbers, people or logos. Do not change anything outside the band.';

// ------------------------------------------------------------------ PNG minimal (sans dependance)
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(buf) { let c = 0xffffffff; for (let i = 0; i < buf.length; i++) c = CRC[(c ^ buf[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
export function tailleDuPng(buf) {
  if (buf.length < 24 || buf.readUInt32BE(0) !== 0x89504e47 || buf.toString('ascii', 12, 16) !== 'IHDR') return null;
  return { largeur: buf.readUInt32BE(16), hauteur: buf.readUInt32BE(20) };
}
export function decoderPng(buf) {
  const t = tailleDuPng(buf); if (!t) throw new Error('ce n\'est pas un PNG : convertir en PNG (8 bits RVB ou RVBA) avant --shift-fix');
  const depth = buf[24], ctype = buf[25], interlace = buf[28];
  if (depth !== 8 || (ctype !== 2 && ctype !== 6) || interlace !== 0) throw new Error('PNG non pris en charge (il faut 8 bits, RVB ou RVBA, sans entrelacement) : le convertir d\'abord');
  const bpp = ctype === 6 ? 4 : 3; const w = t.largeur, h = t.hauteur; const idat = []; let p = 8;
  while (p < buf.length) { const len = buf.readUInt32BE(p), type = buf.toString('ascii', p + 4, p + 8); if (type === 'IDAT') idat.push(buf.subarray(p + 8, p + 8 + len)); if (type === 'IEND') break; p += 12 + len; }
  const raw = zlib.inflateSync(Buffer.concat(idat)); const stride = w * bpp; const out = Buffer.alloc(w * h * 4); const prev = Buffer.alloc(stride); const cur = Buffer.alloc(stride);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)]; raw.copy(cur, 0, y * (stride + 1) + 1, y * (stride + 1) + 1 + stride);
    for (let i = 0; i < stride; i++) {
      const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0; let v = cur[i];
      if (f === 1) v += a; else if (f === 2) v += b; else if (f === 3) v += (a + b) >> 1;
      else if (f === 4) { const pp = a + b - c, pa = Math.abs(pp - a), pb = Math.abs(pp - b), pc = Math.abs(pp - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? b : c; }
      cur[i] = v & 255;
    }
    for (let x = 0; x < w; x++) { const o = (y * w + x) * 4; out[o] = cur[x * bpp]; out[o + 1] = cur[x * bpp + 1]; out[o + 2] = cur[x * bpp + 2]; out[o + 3] = bpp === 4 ? cur[x * bpp + 3] : 255; }
    cur.copy(prev);
  }
  return { w, h, rgba: out };
}
export function encoderPng(w, h, rgba) {
  const stride = w * 4; const raw = Buffer.alloc(h * (stride + 1));
  for (let y = 0; y < h; y++) { raw[y * (stride + 1)] = 0; rgba.copy(raw, y * (stride + 1) + 1, y * stride, (y + 1) * stride); }
  const chunk = (type, data) => { const b = Buffer.alloc(12 + data.length); b.writeUInt32BE(data.length, 0); b.write(type, 4, 'ascii'); data.copy(b, 8); b.writeUInt32BE(crc32(b.subarray(4, 8 + data.length)), 8 + data.length); return b; };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 6;
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw, { level: 6 })), chunk('IEND', Buffer.alloc(0))]);
}
/** Colonne x de la sortie = colonne (x + w/2) mod w de l'entree : la couture (bords gauche/droit) passe au centre. */
export function decalerMoitie(img) {
  const { w, h, rgba } = img; const s = Math.floor(w / 2); const out = Buffer.alloc(rgba.length);
  for (let y = 0; y < h; y++) { const row = y * w * 4; rgba.copy(out, row, row + s * 4, row + w * 4); rgba.copy(out, row + (w - s) * 4, row, row + s * 4); }
  return { w, h, rgba: out };
}
/** Masque RVBA de meme taille : bande centrale TRANSPARENTE (alpha 0 = zone que l'API doit repeindre), le reste opaque. */
export function masqueBandeCentrale(w, h, fraction) {
  const bw = Math.max(16, Math.round(w * fraction / 2) * 2); const x0 = Math.floor((w - bw) / 2); const out = Buffer.alloc(w * h * 4, 255);
  for (let y = 0; y < h; y++) for (let x = x0; x < x0 + bw; x++) out[(y * w + x) * 4 + 3] = 0;
  return { w, h, rgba: out, bande: [x0, x0 + bw] };
}

// ------------------------------------------------------------------ options
export function analyserArgs(argv) {
  const o = { n: 1, 'dry-run': false }; const valeurs = new Set(['prompt', 'prompt-file', 'prompt-text', 'ref', 'shift-fix', 'shift-band', 'n', 'size', 'quality', 'model', 'out']);
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]; if (!a.startsWith('--')) throw new Error(`argument inattendu : ${a}`);
    let [k, v] = a.slice(2).split(/=(.*)/s); if (k === 'dry-run' || k === 'help' || k === 'liste-prompts') { o[k] = true; continue; }
    if (!valeurs.has(k)) throw new Error(`option inconnue : --${k}`);
    if (v === undefined) { v = argv[++i]; if (v === undefined) throw new Error(`--${k} attend une valeur`); }
    o[k] = v;
  }
  o.n = Number(o.n); return o;
}
const AIDE = 'Usage : node tools/maps-blender/fond360_generer.mjs --prompt <c1..c6|b1..b3|fichier> [--ref image] [--shift-fix png] [--n 1] [--size 3072x1024] [--quality high] [--model gpt-image-2.5] [--out dossier] [--dry-run] | --liste-prompts';

// ------------------------------------------------------------------ appel API
function mime(f) { const e = path.extname(f).toLowerCase(); return e === '.jpg' || e === '.jpeg' ? 'image/jpeg' : e === '.webp' ? 'image/webp' : 'image/png'; }
async function appelApi(deps, cle, mode, p) {
  const base = (deps.env.OPENAI_BASE_URL || 'https://api.openai.com').replace(/\/+$/, '');          // jamais le chemin d'un .env : seulement l'adresse
  const signal = AbortSignal.timeout(290000); let res;
  if (mode === 'generations') {
    const corps = { model: p.model, prompt: p.prompt, n: 1, size: p.size, quality: p.quality, output_format: 'png' };
    res = await deps.fetch(base + '/v1/images/generations', { method: 'POST', headers: { Authorization: 'Bearer ' + cle, 'Content-Type': 'application/json' }, body: JSON.stringify(corps), signal });
  } else {
    const f = new FormData(); f.append('model', p.model); f.append('prompt', p.prompt); f.append('n', '1'); f.append('size', p.size); f.append('quality', p.quality); f.append('output_format', 'png');
    f.append(/^gpt-image/.test(p.model) ? 'image[]' : 'image', new Blob([p.image], { type: p.imageMime }), p.imageNom);
    if (p.mask) f.append('mask', new Blob([p.mask], { type: 'image/png' }), 'mask.png');
    res = await deps.fetch(base + '/v1/images/edits', { method: 'POST', headers: { Authorization: 'Bearer ' + cle }, body: f, signal });
  }
  const txt = await res.text();
  let json = null; try { json = JSON.parse(txt); } catch { /* reponse non JSON */ }
  if (!res.ok) {
    const e = json?.error || {}; throw Object.assign(new Error(`HTTP ${res.status} (${masquer(e.type || '?', cle)}/${masquer(e.code || '?', cle)}) : ${masquer(e.message || txt.slice(0, 300), cle)}`), { api: true });
  }
  const b64 = json?.data?.[0]?.b64_json; if (!b64) throw new Error('reponse sans image (champ b64_json absent)');
  return { png: Buffer.from(b64, 'base64'), usage: json.usage ?? null };
}

// ------------------------------------------------------------------ programme
export async function run(argv, deps0 = {}) {
  const racine = deps0.mainRoot ?? mainRoot();
  const deps = { env: process.env, fetch: globalThis.fetch, log: console.log, err: console.error, now: () => new Date(), compteur: path.join(racine, 'captures', 'fond360-compteur.json'),
    sortie: path.join(racine, 'captures', 'fond360-brut'), candidatsEnv: candidatsEnv(), racinePrompts: repoRoot(), ...deps0 };
  const log = (...a) => deps.log(...a), err = (...a) => deps.err(...a);
  let o; try { o = analyserArgs(argv); } catch (e) { err('Erreur :', e.message); err(AIDE); return 1; }
  if (o.help) { log(AIDE); return 0; }
  const prompts = chargerPrompts(deps.racinePrompts);
  if (o['liste-prompts']) { for (const [k, v] of Object.entries(prompts).sort()) log(k.padEnd(4), v.slice(0, 90).replace(/\s+/g, ' ') + '...'); return 0; }

  // prompt
  let id, texte; const choix = [o.prompt, o['prompt-file'], o['prompt-text']].filter((x) => x !== undefined);
  if (choix.length > 1) { err('Erreur : un seul de --prompt, --prompt-file, --prompt-text.'); return 1; }
  try {
    if (o.prompt !== undefined) {
      const k = /^\d+$/.test(o.prompt) ? 'c' + o.prompt : o.prompt;
      if (prompts[k]) { id = k; texte = prompts[k]; }
      else if (fs.existsSync(o.prompt)) { id = path.basename(o.prompt).replace(/\.[^.]+$/, ''); const t = fs.readFileSync(o.prompt, 'utf8'); const m = t.match(/```[^\n]*\n([\s\S]*?)```/); texte = (m ? m[1] : t).trim(); }
      else throw new Error(`prompt « ${o.prompt} » introuvable (essaie --liste-prompts)`);
    } else if (o['prompt-file'] !== undefined) { id = path.basename(o['prompt-file']).replace(/\.[^.]+$/, ''); texte = fs.readFileSync(o['prompt-file'], 'utf8').trim(); }
    else if (o['prompt-text'] !== undefined) { id = 'texte'; texte = o['prompt-text'].trim(); }
    else if (o['shift-fix'] !== undefined) { id = 'raccord'; texte = ''; }
    else throw new Error('il faut --prompt, --prompt-file, --prompt-text ou --shift-fix');
  } catch (e) { err('Erreur :', e.message); return 1; }

  // mode
  if (o['shift-fix'] !== undefined && o.ref !== undefined) { err('Erreur : --shift-fix et --ref ne se combinent pas.'); return 1; }
  const mode = o['shift-fix'] !== undefined ? 'shift-fix' : o.ref !== undefined ? 'edits' : 'generations';
  if (!Number.isInteger(o.n) || o.n < 1 || o.n > PLAFOND) { err(`Erreur : --n doit etre un entier de 1 a ${PLAFOND}.`); return 1; }
  const modele = o.model || deps.env.OPENAI_IMAGE_MODEL || MODELE_DEFAUT; const qualite = o.quality || QUALITE_DEFAUT;
  if (!['low', 'medium', 'high', 'auto'].includes(qualite)) { err('Erreur : --quality = low, medium, high ou auto.'); return 1; }
  const size = o.size || TAILLE_DEFAUT; const vt = verifierTaille(size); if (!vt.ok) { err('Erreur :', vt.erreur); return 1; }
  const bande = o['shift-band'] !== undefined ? Number(o['shift-band']) : 0.24; if (!(bande > 0.05 && bande < 0.8)) { err('Erreur : --shift-band entre 0.05 et 0.8.'); return 1; }
  const outDir = o.out ? path.resolve(o.out) : deps.sortie;
  if (mode === 'shift-fix') texte = texte ? PROMPT_RACCORD + ' Context: ' + adapterPrompt(texte, true) : PROMPT_RACCORD; else texte = adapterPrompt(texte, mode === 'edits');
  const restant = (() => { try { return PLAFOND - lireCompteur(deps.compteur).total; } catch { return null; } })();

  // image(s) d'entree (lues avant de reserver : une erreur de fichier ne consomme rien)
  let entree = null, infoRef = null;
  try {
    if (mode === 'edits') { const f = path.resolve(o.ref); if (!fs.existsSync(f)) throw new Error('--ref : fichier introuvable'); entree = { buf: fs.readFileSync(f), nom: path.basename(f) }; infoRef = path.basename(f); }
    if (mode === 'shift-fix') {
      const f = path.resolve(o['shift-fix']); if (!fs.existsSync(f)) throw new Error('--shift-fix : fichier introuvable');
      const img = decoderPng(fs.readFileSync(f)); const dec = decalerMoitie(img); const mk = masqueBandeCentrale(img.w, img.h, bande);
      // la couleur sous la bande transparente est celle de l'image decalee (le masque ne sert que par son alpha)
      for (let i = 0; i < mk.rgba.length; i += 4) { mk.rgba[i] = dec.rgba[i]; mk.rgba[i + 1] = dec.rgba[i + 1]; mk.rgba[i + 2] = dec.rgba[i + 2]; }
      entree = { buf: encoderPng(dec.w, dec.h, dec.rgba), mask: encoderPng(mk.w, mk.h, mk.rgba), nom: 'decale.png', dims: [img.w, img.h], bande: mk.bande, original: path.basename(f) }; infoRef = path.basename(f);
    }
  } catch (e) { err('Erreur :', e.message); return 1; }

  // compte rendu (dry-run : rien d'envoye, rien d'ecrit)
  const clePresente = !!(deps.env.OPENAI_API_KEY && deps.env.OPENAI_API_KEY.trim());
  const resume = [`mode            : ${mode === 'generations' ? 'generations (texte -> image)' : mode === 'edits' ? 'edits (image de reference + prompt)' : 'edits + masque (shift-fix : decalage de 50 %, bande centrale repeinte)'}`,
    `modele          : ${modele}`, `taille          : ${size}${vt.avert.length ? ' (' + vt.avert.join('; ') + ')' : ''}`, `qualite         : ${qualite}`, `images          : ${o.n} (une a la fois)`,
    `prompt          : ${id}`, `sortie          : ${outDir}`, `compteur        : ${restant === null ? 'illisible' : (PLAFOND - restant) + '/' + PLAFOND + ' images comptees, il reste ' + restant + ' image(s)'}`];
  if (infoRef) resume.push(`image d'entree  : ${infoRef}` + (entree?.dims ? ` (${entree.dims[0]}x${entree.dims[1]}, bande centrale ${entree.bande[1] - entree.bande[0]} px)` : ''));
  if (o['dry-run']) {
    log('DRY-RUN : aucun appel reseau, aucune ecriture, compteur inchange.'); resume.forEach((l) => log(l));
    log(`cle             : ${clePresente ? 'variable d\'environnement presente' : 'non verifiee en dry-run'}`); log('----- prompt envoye -----'); log(texte); log('-------------------------'); return 0;
  }

  // plafond dur
  if (restant === null) { err('Refus : compteur illisible.'); return 2; }
  if (restant < o.n) { err(`Refus : plafond de ${PLAFOND} images. Il reste ${restant} image(s), ${o.n} demandee(s). Aucun appel envoye.`); return 2; }
  const cle = trouverCle(deps.env, deps.candidatsEnv); if (!cle) { err('Erreur : OPENAI_API_KEY introuvable (variable d\'environnement ou fichier .env). Aucun appel envoye.'); return 3; }
  fs.mkdirSync(outDir, { recursive: true });
  const ts = (() => { const d = deps.now(); const p = (x) => String(x).padStart(2, '0'); return `${d.getFullYear()}${p(d.getMonth() + 1)}${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}${p(d.getSeconds())}`; })();
  for (let i = 1; i <= o.n; i++) {
    let c; try { c = reserver(deps.compteur, 1, { prompt: id, mode, modele, taille: size, qualite }, deps.now()); } catch (e) { err('Refus :', masquer(e.message, cle)); return e.plafond ? 2 : 1; }
    log(`Image ${i}/${o.n} : compteur ${c.total}/${PLAFOND}, il reste ${PLAFOND - c.total}. Envoi en cours (une image a la fois, pas de nouvelle tentative automatique)...`);
    const params = { model: modele, prompt: texte, size, quality: qualite };
    if (entree) Object.assign(params, { image: entree.buf, imageNom: entree.nom, imageMime: mode === 'edits' ? mime(entree.nom) : 'image/png', mask: entree.mask });
    let r; try { r = await appelApi(deps, cle, mode === 'generations' ? 'generations' : 'edits', params); }
    catch (e) { err(`Echec de l'appel (l'image reste comptee dans le plafond) : ${masquer(e.message, cle)}`); return 4; }
    const t = tailleDuPng(r.png); const nom = mode === 'shift-fix' ? `${path.basename(entree.original, '.png')}-shiftfix-${ts}-${i}-reponse` : `${id}-${i}-${ts}`;
    fs.writeFileSync(path.join(outDir, nom + '.png'), r.png);
    const avert = []; if (!t) avert.push('la reponse n\'est pas un PNG lisible'); else if (`${t.largeur}x${t.hauteur}` !== size) avert.push(`taille reelle ${t.largeur}x${t.hauteur} differente de la taille demandee ${size}`);
    if (mode === 'shift-fix' && t && (t.largeur !== entree.dims[0] || t.hauteur !== entree.dims[1])) avert.push(`la reponse (${t.largeur}x${t.hauteur}) n'a pas la taille de l'original (${entree.dims[0]}x${entree.dims[1]}) : le recollage devra redimensionner`);
    const meta = { fichier: nom + '.png', prompt_id: id, prompt: texte, mode, modele, taille_demandee: size, taille_reelle: t ? { largeur: t.largeur, hauteur: t.hauteur } : null, qualite, image_numero: i, horodatage: ts,
      endpoint: mode === 'generations' ? 'images/generations' : 'images/edits', usage: r.usage, ref: infoRef, bande_centrale: mode === 'shift-fix' ? { fraction: bande, colonnes: entree.bande } : undefined, reponse_entiere: mode === 'shift-fix' ? true : undefined,
      avertissements: avert, cout: 'non estime : voir usage (jetons) ; prix a calculer avec la grille OpenAI en vigueur' };
    fs.writeFileSync(path.join(outDir, nom + '.json'), JSON.stringify(meta, null, 1));
    log(`  -> ${path.join(outDir, nom + '.png')}`); log(`  taille reelle : ${t ? t.largeur + 'x' + t.hauteur : 'inconnue'} ; usage : ${r.usage ? JSON.stringify(r.usage) : 'non renvoye'}`); avert.forEach((a) => log('  ATTENTION : ' + a));
    if (mode === 'shift-fix') log(`  La reponse repeint TOUTE l'image : recoller la bande centrale avec  python tools/maps-blender/fond360_recoller.py <original> ${path.join(outDir, nom + '.png')}`);
  }
  return 0;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) { run(process.argv.slice(2)).then((c) => process.exit(c)); }
