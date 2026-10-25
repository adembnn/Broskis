// Génération des images des planches d'univers via l'API OpenAI Images.
// Usage : node tools/planches/generer.mjs [id1 id2 ...]   (sans id : toutes les images manquantes)
// La clé est lue dans .env (ligne OPENAI_API_KEY=) et n'est jamais affichée.
// Reprise après coupure : une image déjà présente dans img/ est sautée.
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const iDossier = process.argv.indexOf('--dossier');
const BASE = iDossier >= 0 ? join(ROOT, process.argv[iDossier + 1]) : join(ROOT, 'reports', 'planches-univers');
const IMG = join(BASE, 'img');
mkdirSync(IMG, { recursive: true });

// Clé lue en mémoire, jamais imprimée.
const env = readFileSync(join(ROOT, '.env'), 'utf8');
const cle = env.split(/\r?\n/).find((l) => l.startsWith('OPENAI_API_KEY='))?.slice('OPENAI_API_KEY='.length).trim();
if (!cle) { console.error('OPENAI_API_KEY absente de .env'); process.exit(1); }

// --prompts <fichier> : autre consigne que prompts.json, relative au dossier.
const iPrompts = process.argv.indexOf('--prompts');
const conf = JSON.parse(readFileSync(join(BASE, iPrompts >= 0 ? process.argv[iPrompts + 1] : 'prompts.json'), 'utf8'));
const voulus = process.argv.slice(2).filter((a) => !a.startsWith('--') && a !== process.argv[iDossier + 1] && (iPrompts < 0 || a !== process.argv[iPrompts + 1]));
const images = conf.images.filter((im) => (!voulus.length || voulus.includes(im.id)) && !existsSync(join(IMG, `${im.id}.png`)));
const sautees = conf.images.length - images.length - (voulus.length ? conf.images.filter((im) => !voulus.includes(im.id)).length : 0);
if (sautees > 0) console.log(`${sautees} image(s) déjà présente(s), sautée(s).`);
if (!images.length) { console.log('Rien à générer.'); process.exit(0); }

const usage = existsSync(join(BASE, 'usage.json')) ? JSON.parse(readFileSync(join(BASE, 'usage.json'), 'utf8')) : {};

async function generer(im) {
  const corps = {
    model: conf.modele,
    size: conf.taille,
    quality: conf.qualite,
    n: 1,
    background: 'transparent',
    output_format: 'png',
    prompt: conf.style_commun + '\n\n' + im.prompt,
  };
  for (let essai = 1; essai <= 2; essai++) {
    try {
      const r = await fetch('https://api.openai.com/v1/images/generations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${cle}` },
        body: JSON.stringify(corps),
      });
      // Paramètre refusé (background/output_format) : on retire les deux et on réessaie une fois.
      if (r.status === 400 && essai === 1 && (corps.background || corps.output_format)) {
        const j0 = await r.json().catch(() => ({}));
        const msg0 = j0.error?.message || '';
        if (/background|output_format/i.test(msg0)) {
          console.error(`[${im.id}] paramètre refusé (${msg0.slice(0, 160)}) : nouvel essai sans background/output_format`);
          delete corps.background; delete corps.output_format;
          continue;
        }
        console.error(`[${im.id}] HTTP 400 : ${msg0 || JSON.stringify(j0).slice(0, 300)}`);
        return { im, ok: false, statut: 400, message: msg0 };
      }
      const j = await r.json().catch(() => ({}));
      if (!r.ok) {
        console.error(`[${im.id}] HTTP ${r.status} (essai ${essai}) : ${j.error?.message || JSON.stringify(j).slice(0, 300)}`);
        if (r.status === 400 || essai === 2) return { im, ok: false, statut: r.status, message: j.error?.message };
        continue; // une seule relance, sur erreur non-400
      }
      const b64 = j.data?.[0]?.b64_json;
      if (!b64) { console.error(`[${im.id}] pas de b64_json dans la réponse`); return { im, ok: false }; }
      writeFileSync(join(IMG, `${im.id}.png`), Buffer.from(b64, 'base64'));
      if (j.usage) usage[im.id] = j.usage;
      console.log(`[${im.id}] OK`);
      return { im, ok: true };
    } catch (e) {
      console.error(`[${im.id}] réseau (essai ${essai}) : ${String(e).slice(0, 200)}`);
      if (essai === 2) return { im, ok: false };
    }
  }
}

// 3 requêtes en parallèle au plus.
const resultats = [];
const file = [...images];
async function ouvrier() {
  while (file.length) {
    const im = file.shift();
    resultats.push(await generer(im));
  }
}
await Promise.all([ouvrier(), ouvrier(), ouvrier()]);
writeFileSync(join(BASE, 'usage.json'), JSON.stringify(usage, null, 2));
const ko = resultats.filter((r) => !r.ok);
console.log(`Terminé : ${resultats.length - ko.length}/${resultats.length} réussies.`);
process.exit(ko.length ? 1 : 0);
