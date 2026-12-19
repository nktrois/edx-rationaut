# Réglages

*[English](settings.md) · Français* · [Retour au README](../README.fr.md)

Chaque analyse est décrite par un fichier JSON. Pars d'un modèle du dossier [examples](../examples).

## À remplir

| Champ | Sens |
|---|---|
| `niveau` | `"A"` pour des images, `"B"` pour des coups bruts |
| `cartes` | un nom par élément, avec son `fichier` (chemin depuis le dossier du projet) |
| `rapports` | liste de rapports, `x` divisé par `y` |
| `canal` | images couleur seulement : `R`, `G`, `B` ou `luminance` (`gris` pour un seul plan) |

## Facultatif

| Champ | Défaut | Sens |
|---|---|---|
| `bloc` | 1 | regroupe les pixels en carrés de ce côté : somme des coups, moyenne des images |
| `sigma` | 0 | lissage gaussien, en pixels, après regroupement. Le même sur les deux cartes |
| `min_effectif` | 10 | coups effectifs minimum dans chaque carte, (signal)² / variance |
| `max_relatif` | 0,35 | incertitude relative maximum du rapport |
| `seuil` | aucun | rapport à dépasser. À choisir pour chaque couple, avant de regarder les cartes |
| `pixel_um` | aucun | taille d'un pixel en µm, pour la barre d'échelle |
| `matrice` | aucun | image noir et blanc de la zone de référence, pour en donner la médiane |
| `dy_dx` | `[0, 0]` | par carte, décalage à corriger en pixels entiers (bas, droite) |
| `fond`, `facteur` | aucun | par carte de coups, fichier de fond indépendant et son coefficient |
| `separateur` | virgule | CSV : point-virgule ou tabulation possibles |
| `max_carte` | automatique | haut de l'échelle de couleur. Ne change aucun calcul |
| `hist_classes` | 50 | nombre de barres de l'histogramme |
| `synthetique` | `false` | `true` pour des données simulées, qui sont alors marquées partout |

Les limites de 10 coups et de 35 % sont des choix pratiques. Elles écartent les rapports trop incertains, sans garantir un niveau de confiance.

## Test par rapport à un seuil

Avec des coups bruts, le rapport d'analyse peut dire où le rapport est vraiment au-dessus ou au-dessous du seuil. Le test reste bloqué tant que les cinq conditions de `verification` ne sont pas passées à `true` : voir le [guide](guide.fr.md).

| Option de `audit.py` | Défaut | Sens |
|---|---|---|
| `--minimum` | 0,50 | signale les cartes dont moins de la moitié est exploitable |
| `--cible` | 0,90 | part exploitable considérée comme étendue |
| `--alpha` | 0,05 | risque maximum d'au moins une fausse décision par champ |
| `--lectures` | 1 | nombre de lectures prévues du même champ, à fixer à l'avance |
| `--lang` | `en` | langue des figures, du rapport et des tableaux : `en` ou `fr`. Marche aussi avec `edx.py` |

## Figures

PNG à 450 ppp et PDF, en 90 et 190 mm de large. Palette cividis, pixels cachés en gris clair, aucun lissage d'affichage. La barre d'échelle n'apparaît que si `pixel_um` est donné.
