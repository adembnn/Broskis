// Transcode les voix (public/assets/voices/**/*.wav) en Ogg Opus mono 48 kb/s, met à jour le manifeste
// (champ "file" de chaque réplique) puis supprime les WAV. Cible : WebView Android (Chrome lit Opus).
// Usage : node tools/poids/transcoder-voix.mjs
import { readdirSync, readFileSync, writeFileSync, unlinkSync, existsSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';

const RACINE = resolve(new URL('../..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const VOIX = join(RACINE, 'public', 'assets', 'voices');
const MANIFESTE = join(VOIX, 'manifest.json');

const lister = (d) => readdirSync(d, { withFileTypes: true }).flatMap((e) => {
  const p = join(d, e.name);
  return e.isDirectory() ? lister(p) : [p];
});

const wavs = lister(VOIX).filter((f) => f.toLowerCase().endsWith('.wav'));
let avant = 0;
let apres = 0;
for (const wav of wavs) {
  const ogg = wav.replace(/\.wav$/i, '.ogg');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-c:a', 'libopus', '-b:a', '48k', '-ac', '1', ogg]);
  if (!existsSync(ogg) || statSync(ogg).size === 0) throw new Error(`échec du transcodage : ${wav}`);
  avant += statSync(wav).size;
  apres += statSync(ogg).size;
}

const manifeste = JSON.parse(readFileSync(MANIFESTE, 'utf8'));
let remplacees = 0;
for (const role of Object.values(manifeste)) {
  for (const liste of Object.values(role)) {
    for (const entree of liste) {
      if (typeof entree.file === 'string' && entree.file.endsWith('.wav')) {
        entree.file = entree.file.replace(/\.wav$/, '.ogg');
        remplacees++;
      }
      if (!existsSync(join(VOIX, entree.file))) throw new Error(`fichier absent : ${entree.file}`);
    }
  }
}
writeFileSync(MANIFESTE, JSON.stringify(manifeste, null, 2) + '\n');
for (const wav of wavs) unlinkSync(wav);

const mo = (o) => (o / 1024 / 1024).toFixed(2) + ' Mo';
console.log(`${wavs.length} voix transcodées : ${mo(avant)} -> ${mo(apres)} ; ${remplacees} entrées du manifeste mises à jour.`);
