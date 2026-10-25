# R5 · Ce qu'il faut optimiser avant le test Voodoo de 3 jours (recherche du 2026-10-25)

**Décision débloquée** : priorités avant le test (build mobile, mesure, première session, vidéo publicitaire).
Sources publiques seulement, aucun brief Voodoo : seuils à confirmer avec eux.

## 1. Comment Voodoo teste
- Campagne payée par Voodoo, plafonnée en dollars et en durée (voodoo.io/terms-platform) ; ~4 jours cités (discussions.unity.com/t/how-does-voodoos-prototyping-work/789350).
- Le studio fournit : identifiant store, Facebook App ID, vidéo de gameplay, icône (publishers.bitbite.games/guides/cpi-tests-explained).
- Tableau de bord publidash.voodoo.io ; historiquement iOS, pubs Facebook + Snapchat (jusqu'à 10 vidéos testées en parallèle, forbusiness.snapchat.com).
- Pays : historiquement US et pays riches (fiabilité moyenne) ; en 2025 on prouve aussi la rétention sur Android en pays moins chers (turbine.games/2025/04/07/turbine-hybrid-casual-playbook).
- Mesuré : CPI (coût par installation) et taux de clic côté pubs ; rétention J1, temps de jeu, taux de victoire, durée des parties côté jeu (gamedeveloper.com, « flexible KPIs »).
- Voodoo vise surtout l'hybridcasual en 2025-2026 (voodoo.io/news) : jeu plus profond, au moins 15 % de rétention J7 sur le cœur de jeu, pubs + achats (gameworldobserver.com, 07/2023). Broskis entre naturellement dans cette case.

## 2. Seuils publics

| Métrique | Seuil | Fiabilité |
|---|---|---|
| Rétention J1 | 45-55 % (ancien) ; 35 % + 30 min sur Android pays moins chers (2025) | indicatif |
| Rétention J7 | 15-22 % | fiable (Voodoo) |
| CPI | < 0,25-0,30 $ hypercasual US ; toléré jusqu'à 1,60 $ si J7 à 22 % | fiable (2023) ; « < 1 $ US iOS » en 2025 |
| Temps de jeu | 30-50 min/jour | cas publiés (TapNation, Voodoo) |
| Rentabilisation | 50 % à J7, 100 % à J30 | indicatif, non mesurable en 3 jours |

Pas de seuil dur depuis ~2019 : un CPI moyen se rattrape par une bonne rétention et du temps de jeu. Pour Broskis, le plus déterminant sera probablement **vidéo (clic, CPI) + J1 et temps de jeu**.

## 3. Ce qu'un test de 3 jours mesure vraiment
- J0-J1 : clic et CPI des vidéos ; les 2-3 premières secondes décident.
- J1-J2 : rétention J1 et temps de la première session ; un plantage ou un chargement lent au premier lancement la détruit.
- Pas mesurable : J7 réel, valeur à vie ; Voodoo extrapole ou prolonge.
- Prêt dès le premier lancement : moins de 3 s jusqu'au jeu, aucun tutoriel en texte, une première victoire dans la première session, aucun compte ni permission avant le premier match, éventuellement une pub récompensée bien placée.

## 4. Ce que Voodoo fournit et demande
- Fournit : campagne, vidéos publicitaires faites depuis notre vidéo, tableau de bord, réglage à distance et tests A/B (Voodoo Tune), SDK tout-en-un (voodoo.io/publishing-2).
- Demande : build publiable, compte Facebook Developer, fiche store, intégration de leur SDK. **Risque : SDK pensé pour Unity, compatibilité avec un jeu web emballé (Capacitor) à vérifier avec eux.**

## 5. Recommandations, par impact
1. La vidéo d'abord : 3 à 5 variantes de 15-30 s, accroche en moins de 2 s, vrai combat, KO visible.
2. Première session millimétrée : un combat gagnable contre un bot facile en moins de 60 s, sans compte.
3. Temps de jeu : combat de 60-90 s, « Rematch » immédiat, progression visible.
4. Zéro plantage ni saccade au premier lancement, mesuré sur un vrai Android milieu de gamme.
5. Régler la question du SDK avec Voodoo avant de coder ; plan B : mesure maison (Firebase) et exports.

## Questions à poser à Voodoo
1. Pays, plateforme (iOS, Android ?) et budget du test ?
2. Quels indicateurs et quels seuils décident du passage à l'échelle pour un jeu de combat hybrid ?
3. Leur SDK est-il obligatoire, et compatible avec une WebView / Capacitor ?
4. Font-ils les vidéos ou attendent-ils les nôtres ? Combien de variantes ?
5. Faut-il une monétisation (pub récompensée) pendant le test ?
6. Publication publique sur le store ou piste de test fermée ?

Limite : tableau de bord et conditions complètes de Voodoo non consultés ; chiffres hors voodoo.io à confirmer.
