# Passe de nuit de la piscine (#13) : mesures
Rien de visuel n'est retenu. Captures du vrai moteur (Playwright, Chromium), `?map=pool&fond=c4[&nuit=A|B|C]`, adversaire immobile, monde gelé pour les masques. Héros mesuré = le Knight en sweat rouge des captures (pas le vermillon `#AF430B` de la palette B2 : le moteur n'a pas encore le héros final). Bruts : `ref/`, `A/`, `B/`, `C/` (`mesures-*.json`, `synthese-*.txt`, `rendu.json`).

## Méthode (832×384, caps 0/90/180/270, pire cap affiché)
- Sol = carrelage du bassin (sol, pente, parois) : masque exact par image d'identifiants (matériau `M_terrain` sous y = -0,05 en vert, tout le reste en magenta), hors héros et hors accessoires. Luminance 0-255 = Rec. 709 sur le sRGB de l'image.
- Fond = pixels du panorama c4 (masque par image à panorama caché). Contraste = (L clair + 0,05) / (L sombre + 0,05), luminance relative linéaire ; vision normale, protanopie, deutéranopie, tritanopie (Machado 2009, sévérité 1). Héros contre la **médiane** du sol ; « pire » = pire du 10e et du 90e centile du sol.
- Écrasés = luminance < 20/255 sur l'image entière sans interface (l'encre des contours compte : 8 % pour la référence).

## Résultats
| | Réf | A nuit douce | B les phares | C heure bleue |
|---|---|---|---|---|
| luminance moyenne du sol (0-255) | 162,6 | 96,5 | 82,4 | 88,2 |
| sol : 5e centile le plus bas / part sous 90 (pire cap) | 38,5 / 17 % | 16,9 / 37 % | 10,6 / 67 % | 11,1 / 52 % |
| saturation HSV moyenne (image) | 0,59 | 0,59 | 0,62 | 0,76 |
| pixels écrasés, moyenne / max | 8,4 / 10,8 % | 16,3 / 17,6 % | 24,6 / 26,0 % | 10,1 / 13,6 % |
| héros / sol (médiane) normal · protan · deutan · tritan | 2,0 · 2,4 · 1,8 · 2,0 | 1,5 · 1,9 · 1,3 · 1,4 | 1,1 · 1,1 · 1,3 · 1,2 | 1,1 · 1,2 · 1,0 · 1,1 |
| héros / sol, pire des extrêmes (normal) | 1,0 | 1,6 | 2,0 | 1,8 |
| héros / fond (médiane) normal · protan · deutan · tritan | 2,9 · 2,4 · 3,2 · 3,0 | 1,9 · 1,6 · 2,2 · 2,1 | 2,8 · 2,3 · 3,2 · 3,0 | 1,2 · 1,2 · 1,3 · 1,1 |
| lumières dynamiques (hors hémisphère) | 2 (clé + ponctuelle à 0) | 3 (clé + 2 spots) | 3 | 3 |
| exposition / console | 1,1 / 0 erreur | 1,0 / idem | 1,0 / idem | 1,0 / idem |

**Aucune variante n'atteint 3:1 entre le héros et le sol, et la référence non plus (2,0).** Le sweat rouge a une luminance maximale d'environ 0,2 ; un sol à 90/255 (L 0,10) donne au mieux 1,7:1. Les deux exigences (sol ≥ 90/255 et héros ≥ 3:1 sur le sol) ne tiennent pas ensemble avec ce héros : il faut un sol plus sombre que 60/255 hors flaques, ou un héros plus clair. Un essai de B avec rond de lumière à 5 (héros presque blanc) a donné 2,4:1 contre le sol et 9:1 contre le fond, mais le héros était brûlé : non gardé. Le héros se détache surtout par la teinte (rouge chaud sur bleu/jaune) et par le rond de lumière.
Sol ≥ 90/255 hors faisceaux (critère de A) : **non tenu** (A : moyenne 96, mais 37 % des pixels sous 90, dont les ombres de la lune).

## Coût
`node tools/perf/telephone.mjs --map pool --secs 40 --url "http://localhost:5201/?fond=c4&nuit=X"` (Galaxy A55 simulé, serveur de **développement** : `?nuit` n'existe qu'en développement ; PC sans frein CPU, score 98,8 contre cible 103,6) :
| | i/s moyen | 1 % bas | pire image | tâches > 50 ms | appels p95 / max | triangles p95 | verdict |
|---|---|---|---|---|---|---|---|
| Réf | 141,6 | 52,8 | 111 ms | 3 | 122 / 140 | 61 248 | PASSE |
| A | 140,7 | 43,8 | 97 ms | 2 | 140 / 157 | 70 514 | PASSE |
| B | 141,2 | 48,1 | 97 ms | 2 | 142 / 157 | 71 376 | PASSE |
| C | 141,1 | 46,7 | 104 ms | 3 | 137 / 145 | 69 752 | PASSE |
Une première série, lancée pendant que d'autres sessions chargeaient le PC, avait donné ÉCHEC (B : 26 i/s, résolution baissée par le gouverneur) : bruit de machine, pas de réglage ; la série ci-dessus est la seconde, PC calme. Le surcoût réel est de l'ordre de +11 ms par image au plein écran du A55 en `q=high` (`nuit-fps.mjs`, bruité) : spots ≈ 3 ms, flaques ≈ 3 ms, faisceaux ≈ 1 ms, anneau de décor ≈ 3 ms. Anneau de décor : 8 400 triangles, 9 appels (instances). Total B : 73 354 triangles max (budget 80 000), +17 appels au pire contre la référence.

## Contrôles
- `npm run verifier` : build « ✓ built in 1.14s », « Images/seconde : 60 », « Aucune erreur console. », `exit verifier=0` (`verifier.log`).
- Autres maps (`tools/arenes/autres-maps.mjs`, 832×384, caméra posée, avant = `3bd7364`) : panoramas identiques (0 pixel de différence) pour archipel, galion (6 361 px dans les deux versions, eau animée), cuisine ; images complètes : archipel 981 px (bruit entre deux exécutions de l'avant : 2 141), galion 18 616 (bruit : 50 490), **cuisine 211 px d'écart de 1/255, alors que deux exécutions de l'avant donnent 0** : non expliqué (sans `?nuit`, `installerNuit` ne fait rien ; à revérifier à froid). Pas « au pixel près » démontré pour la cuisine.
- Herbe : couleur de remplacement du gazon forcée en magenta puis captures aux 4 caps (832×384 et 1600×900) : 0 pixel de gazon sur le terrain (`nuit-herbe.mjs`, `herbe/`). Les 58 à 405 pixels « magenta » détectés sont le visage du héros.
- Textures du bitume (1024, 16 cases) et du kit (8 cases) : 24 PASS / 0 FAIL à `tex_cartoon_audit.py` sans toucher à ses seuils (`audit-textures-nuit.txt`). Voitures : 20, 0 chevauchement (test de boîtes orientées au chargement).
