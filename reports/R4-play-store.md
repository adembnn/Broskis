# R4 · Publier BROSKIS sur Google Play en partant de zéro (recherche du 2026-10-25)

**Décision débloquée** : calendrier et liste des tâches pour publier le jeu (1 joueur contre bot, hors ligne, sans IA, sans compte) sans compte Play Console existant.

## 1. Compte développeur

| | Personnel | Organisation |
|---|---|---|
| Frais | 25 $ une fois | 25 $ une fois |
| Vérification | pièce d'identité + adresse légale, email et téléphone vérifiés | numéro D-U-N-S obligatoire (gratuit, quelques jours à ~30 j), document d'entreprise, site web |
| Affichage public | nom légal + pays | nom de l'organisation |
| Test fermé avant production | oui (§2) | non |

Sources : support.google.com/googleplay/android-developer/answer/6112435 et /13628312. Plan « distribution limitée » gratuit (20 appareils max, pas de publication publique) : inadapté (answer/16604405).

## 2. Test fermé obligatoire (comptes personnels créés après le 13/11/2023)
- Au moins 12 testeurs inscrits en continu pendant au moins 14 jours consécutifs (20 jusqu'à fin 2024). Source : answer/14151465.
- Production verrouillée tant que ce n'est pas rempli ; ensuite demande d'accès + questionnaire, examen ≤ 7 j en général.
- Les testeurs doivent vraiment lancer l'app ; Google peut demander de prolonger.
- Un compte organisation y échappe.

## 3. Exigences techniques
- Format AAB obligatoire.
- API cible : Android 16 (API 36) exigée depuis le 31/08/2026 pour nouvelles apps et mises à jour, extension possible jusqu'au 01/11/2026 (developer.android.com/google/play/requirements/target-sdk). Viser 36.
- Play App Signing (clé d'upload locale), choix irréversible.
- 64 bits obligatoire si code natif.
- Module de base ~200 Mo max (au-delà : Play Asset Delivery).

## 4. Formulaires obligatoires (App content, answer/9859455)
- Classification IARC : bagarre cartoon sans sang → typiquement Everyone 10+ / PEGI 7 (answer/9878810).
- Data safety : obligatoire même sans collecte (« aucune donnée »).
- Politique de confidentialité : URL publique obligatoire même sans collecte.
- Public cible : inclure les moins de 13 ans fait entrer dans « Designed for Families » (contraintes fortes). Déclarer 13+ évite ce programme. **À arbitrer par Adem.**
- Publicité et achats intégrés : déclaration oui/non.
- Annonce du 15/07/2026 (answer/17134731) : enregistrement des apps dans Play Console, durcissement mineurs/chat ; sans impact direct.

## 5. Fiche du store (answer/9866151)
- Icône 512×512 PNG ≤ 1 Mo ; image de présentation 1024×500 ; au moins 2 captures téléphone (paysage attendu pour un jeu) ; vidéo YouTube optionnelle mais recommandée.
- Titre ≤ 30 caractères, description courte ≤ 80, complète ≤ 4000 (anglais).

## 6. Calendrier réaliste (compte personnel)

| Jour | Étape |
|---|---|
| J0 | Compte Google + Play Console, 25 $, pièce d'identité |
| J0–J2 | Vérification d'identité |
| J0–J3 | AAB signé, icône, visuels, captures, page de confidentialité en ligne |
| J2–J3 | Création de l'app, formulaires, fiche |
| J3 | Piste de test fermé + recrutement des 12 testeurs (goulot) |
| J3–J17 | 14 jours de test fermé (incompressible) |
| J17 | Demande d'accès production |
| J17–J24 | Examen Google |
| ≈ J24–J30 | Publication |

Chemin critique : 14 jours de test fermé puis ~7 jours d'examen, soit 3 à 4 semaines de la création du compte à la mise en ligne.

## 7. Alternative : publication par un éditeur (ex. Voodoo)
- Sous le compte organisation de l'éditeur : pas de test fermé, en ligne en quelques jours.
- Mais l'app s'affiche à son nom, il détient la fiche, les statistiques et la signature ; accord juridique nécessaire (propriété, revenus). Transfert possible plus tard.
- Variante : compte organisation avec une entité qui a déjà un D-U-N-S (échappe au test fermé, garde votre nom).

## 8. Incertain
- Seuil de 12 testeurs à revérifier dans Play Console au moment du test.
- Délais de vérification d'identité et d'examen variables.
- Critère d'« engagement » des testeurs non chiffré publiquement.
- Nouvelles obligations de vérification des développeurs (juillet 2026) en cours de déploiement.
- Pages Play Console authentifiées non consultées.
