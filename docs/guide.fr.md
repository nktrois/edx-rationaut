# Guide

*[English](guide.md) · Français* · [Retour au README](../README.fr.md) · [Réglages](settings.fr.md) · [Méthodes](methods.fr.md)

## Préparer les fichiers

Mets des copies de tes exports dans un sous-dossier du projet. Git les ignore, elles ne seront pas publiées. Toutes les cartes doivent couvrir la même zone avec le même nombre de pixels.

- **Images** (`niveau` A) : précise le canal de couleur. Le rapport reste visuel, même avec un TIFF 16 bits.
- **Coups bruts** (`niveau` B) : des entiers par pixel, en CSV sans en-tête ou en TIFF gris 16 bits. Pas de carte normalisée, filtrée ou corrigée. Des nombres entiers ne suffisent pas à prouver que ce sont des coups : vérifie ton export.

## Lancer

```bash
python edx.py mon_champ.json --lang fr
python audit.py mon_champ.json --lang fr
```

`edx.py` écrit les cartes, les histogrammes, les valeurs (NPZ) et une trace des réglages. `audit.py` écrit une page HTML qui résume la part exploitable de chaque carte et les alertes. Il accepte aussi plusieurs fichiers, ou un dossier qui ne contient que des configurations.

## Activer le test de seuil

Ajoute ceci à ton fichier, et passe à `true` seulement ce que tu as vérifié :

```json
{
  "verification": {
    "coups_bruts": false,
    "fenetres_independantes": false,
    "expositions_comparables": false,
    "alignement_verifie": false,
    "seuil_predefini": false
  }
}
```

Il faut les cinq, un seuil positif, pas de fond soustrait et pas de saturation. Passer le seuil ne prouve pas la nature chimique d'un point. Si tu lis plusieurs fois le même champ, donne le nombre total avec `--lectures` : deux tailles de blocs à trois instants comptent pour six.

## Refaire les vérifications

```bash
python simulations/simulate.py
python simulations/sensitivity.py
python -m unittest tests.test_core tests.test_report tests.test_assumptions tests.test_language
python open_data/external.py --download
python open_data/gallery.py
```

Les deux dernières lignes téléchargent environ 82 Mo depuis Zenodo, contrôlent les empreintes des fichiers et refont les figures. Il faut `bsdtar` pour ouvrir les archives 7z : sous Windows 10 et suivants, c'est le `tar.exe` du système.
