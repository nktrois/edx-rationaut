<p align="center"><img src="docs/logo.svg" width="140" alt="EDX RatioNaut logo"></p>

<h1 align="center">EDX RatioNaut</h1>

<p align="center"><strong>Divise deux cartes EDX, et montre à quels pixels du résultat tu peux te fier.</strong></p>

<p align="center"><a href="README.md">English</a> · Français</p>

<p align="center">
  <a href="https://github.com/nktrois/edx-rationaut/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/nktrois/edx-rationaut/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.11" src="https://img.shields.io/badge/python-3.11-b5371f">
  <img alt="MIT" src="https://img.shields.io/badge/licence-MIT-b5371f">
</p>

<h3 align="center"><a href="https://nktrois.github.io/edx-rationaut/">▶ Ouvrir l'appli</a></h3>

<p align="center">Rien à installer. Tes cartes ne quittent jamais ton ordinateur.</p>

<p align="center"><img src="docs/app.fr.webp" width="900" alt="L'appli sur un alliage Cr-Nb-Ti-Zr : vignettes des éléments, carte Cr/Nb séparée par un seuil, particules riches en chrome remplies en rouge, histogramme et statistiques"></p>

## Mode d'emploi en une minute

1. **Dépose tes cartes**, un fichier par élément, toutes de la même zone. Les PNG en couleur marchent, les coups bruts sont mieux. Pas de carte sous la main ? Clique sur **Exemple**.
2. **Choisis deux éléments** : *Haut* pour celui qui t'intéresse, *Bas* pour celui auquel tu le compares. Les noms viennent des noms de fichiers, clique dessus pour les corriger.
3. **Nettoie.** Regroupe les pixels quand il y a trop peu de coups. Avec des images, coupe la barre d'échelle imprimée et cache les trous.
4. **Mesure une phase.** Dans l'onglet *Phase*, choisis ce que tu seuilles (le rapport, un élément ou l'image électronique) et déplace le curseur jusqu'à ce que le rouge couvre bien la phase. Tu obtiens sa part de la surface, le nombre de particules et leur taille.
5. **Exporte** la figure (PNG, SVG) et les réglages.

Pour t'en servir hors ligne, télécharge ce dépôt (**Code › Download ZIP**) et ouvre `index.html`.

## Un vrai exemple : quelle part de cet alliage occupent les particules ?

Le bouton **Exemple** charge les coups bruts d'un alliage Cr-Nb-Ti-Zr, publiés par M. Knapek. Les particules ont plus de chrome et moins de niobium que l'alliage autour, donc Cr/Nb sépare nettement les deux : 1,26 dedans, 0,13 dehors.

| | Surface occupée par les particules |
|---|---:|
| Rapport Cr/Nb, seuil automatique (0,654) | 13,2 % |
| Image électronique, seuil de gris automatique | 14,3 % |

Les deux viennent de l'onglet *Phase*, avec des pixels regroupés 2 × 2 et le seuil automatique d'Otsu. Les deux résultats sont d'accord sur 98,7 % des pixels. Le seuil compte : de 0,4 à 0,9, le résultat passe de 15,0 à 11,7 %, surtout à cause du bord des particules. C'est une part de surface sur un seul champ, pas une fraction massique, et elle ne dit pas de quelle phase il s'agit. Dans les particules, le rapport varie de 0,132 d'un pixel à l'autre, pour une incertitude annoncée de 0,124.

<p align="center"><img src="docs/app-figure.fr.webp" width="520" alt="Figure exportée : particules en rouge, barre d'échelle de 50 µm et histogramme"></p>

## Pourquoi ne pas regarder seulement le rapport ?

<p align="center"><img src="docs/division.webp" width="830" alt="Carte du niobium, carte du titane, puis leur rapport. Grain de niobium A : 44,3, 0,6, rapport 75. Grain de molybdène B : 5,6, 0,9, rapport 6,4. Alliage C : 7,6, 7,2, rapport 1,1"></p>

<p align="center"><sub>Un alliage métallique, <b>AlTiNbMoCr</b>, fait de poudres mélangées puis frittées. <b>A</b> : grain de niobium. <b>B</b> : grain de molybdène. <b>C</b> : l'alliage autour. Les nombres sont les coups de rayons X moyens par pixel, puis leur rapport.</sub></p>

**Le grain B s'allume sur la carte Nb/Ti, et pourtant il donne moins de coups de niobium que l'alliage autour.** C'est du molybdène, avec presque pas de titane : diviser par presque rien le rend brillant. Une carte de rapport seule peut tromper, alors RatioNaut revient toujours aux deux cartes d'origine.

## Assez de coups, ou pas ?

<p align="center"><img src="docs/counts.png" width="830" alt="Même carte Nb/Ti, pixels regroupés par 1, 2 et 4. Part de la carte avec assez de coups : 0, 69 et 97 %"></p>

Un pixel avec trois coups donne un rapport, mais il ne vaut pas la peine d'être lu. Avec les coups bruts, RatioNaut calcule l'incertitude de chaque rapport et cache les pixels qui n'ont pas assez de coups. Sur cet alliage, presque aucun pixel seul ne passe. Regroupés par 2 × 2, les deux grains restent cachés, parce qu'ils ont très peu de titane. Par 4 × 4, 97 % de la carte devient lisible, avec moins de détail. (L'image 1 × 1 montre les rapports avant de cacher quoi que ce soit.)

## Vérifié sur un verre connu

<p align="center"><img src="docs/standard.fr.png" width="830" alt="Ca/Si dans un verre du NIST : certifié 0,161, fond retiré 0,160, fond laissé 0,178. L'écart entre blocs correspond à l'incertitude annoncée"></p>

C'est un verre de référence, dont la composition est certifiée par le NIST. RatioNaut compte des rayons X : il a donc d'abord fallu convertir le rapport de coups en atomes, avec un minéral de formule connue, la wollastonite. **Une fois le fond retiré, Ca/Si tombe à moins de 1 % du certificat. Si on laisse le fond, il est 10 % trop haut.** L'écart entre les blocs correspond aussi à l'incertitude annoncée. [Tous les résultats, même les moins bons](docs/open_data.fr.md#verre-de-composition-certifiée).

## Outils en ligne de commande

Les scripts Python font le même calcul sur beaucoup de cartes à la fois, avec une carte de fond, un contrôle d'alignement et un rapport complet.

```bash
pip install -r requirements.txt
python simulations/simulate.py
python audit.py examples/simulated.json --lang fr
```

Ça fabrique des cartes simulées et un rapport à ouvrir dans ton navigateur. Rien ne quitte ton ordinateur. Sans `--lang fr`, tout sort en anglais.

### Avec tes cartes

1. Exporte une carte par élément : même zone, même taille, sans légende ni barre d'échelle.
2. Copie un modèle du dossier [examples](examples) et mets les noms de tes fichiers : `raw_counts.json` pour des coups (CSV, TIFF 16 bits), `images.json` pour des images (PNG, TIFF, BMP).
3. Lance :

```bash
python edx.py mon_champ.json --lang fr      # cartes de rapport, histogrammes, valeurs
python audit.py mon_champ.json --lang fr    # rapport à lire
```

Prends les coups bruts dès que tu peux. Une image donne seulement un rapport visuel, sans incertitude, parce que les réglages d'affichage changent ses valeurs.

## Polis ton échantillon. S'il te plaît.

**Pour un résultat solide, il faut une coupe plane, polie miroir.** Aucun logiciel ne polira ton échantillon à ta place, celui-ci non plus.

## Bon à savoir

- **C'est un outil à interpréter, pas une vérité absolue.** Le résultat dépend du seuil, du regroupement et du champ choisis. Compare-le aux cartes d'origine et à ce que tu sais du matériau.
- **Un rapport de coups n'est pas une concentration.** L'absorption et les pics qui se recouvrent ne sont pas corrigés. L'appli ne retire pas le fond ; les scripts Python le font si tu [donnes une carte de fond](docs/settings.fr.md).
- **Les cartes doivent être alignées.** L'appli corrige seulement de petites différences de taille. Les scripts Python préviennent quand les cartes semblent décalées, puis c'est toi qui entres le décalage.
- **Les éléments légers sont moins justes.** Sur le même verre, le sodium sort 13 % trop bas.

## Pour aller plus loin

Les calculs sont vérifiés par 27 tests, des cartes simulées et six jeux de données ouverts : [méthodes et simulations](docs/methods.fr.md), [essais sur données ouvertes](docs/open_data.fr.md), [réglages](docs/settings.fr.md), [guide](docs/guide.fr.md).

## Crédits

Exemple de l'appli : [données EDS brutes d'un alliage Cr-Nb-Ti-Zr](https://doi.org/10.5281/zenodo.15424511) de M. Knapek (2025), fichier `EDS_Fig9b.h5`, CC BY 4.0, publiées avec [cet article](https://doi.org/10.1016/j.mtcomm.2025.112951). Quatre fenêtres d'éléments et l'image électronique ont été extraites, valeurs inchangées. Les auteurs n'ont pas relu nos résultats.

Images tirées de données ouvertes : [cartes EDS d'alliages réfractaires frittés](https://doi.org/10.5281/zenodo.13834660) de J. Kozlík (2024), CC BY 4.0, publiées avec [cet article](https://doi.org/10.1007/s11661-024-07595-2). Nous les avons recadrées, colorées et divisées. Les auteurs ne les ont pas relues. Cartes du verre et des minéraux : [T. Lam (2026)](https://doi.org/10.5281/zenodo.21299375), CC BY 4.0. Les autres jeux de données sont crédités sur la [page des données ouvertes](docs/open_data.fr.md).

Les données appartiennent à leurs auteurs et restent sous [licence Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr), y compris l'exemple dans l'appli et les figures qui en sont tirées. La licence MIT ne couvre que le code.

Code de Hugo Lefer, [licence MIT](LICENSE). Pour le citer : [CITATION.cff](CITATION.cff).
