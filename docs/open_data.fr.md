# Essais sur données ouvertes

*[English](open_data.md) · Français* · [Retour au README](../README.fr.md)

## Origine et usage

Six archives Zenodo de cinq équipes. Les deux acquisitions de Manchester proviennent de la même équipe. Les métadonnées indiquent [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) pour les six jeux. Les fichiers sources ne sont pas redistribués, sauf le petit extrait qui sert d'exemple dans l'appli. Les totaux, rapports et simulations de partage sont nos calculs, sans approbation des auteurs.

1. J. Donoghue, A. Vamvakeros, R. Docherty et S. J. Cooper (2025), Battery Imaging Library: Laboratory 2D FIB EDX NMC811 electrode, [fast, raw data](https://doi.org/10.5281/zenodo.17167544) et [slow, raw data](https://doi.org/10.5281/zenodo.17167545). Acquisitions réalisées à l'Université de Manchester. La version rapide antérieure 17073544 fournit le même fichier, MD5 identique. Les auteurs demandent de citer [Battery Imaging Library](https://www.batteryimaginglibrary.com) et l'article de R. Docherty et al. (2026), [Battery imaging library: multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all](https://doi.org/10.1039/D6DD00321D). L'année du papier publié diffère de la prépublication mentionnée dans les notices. Les notices précisent une vocation académique et pédagogique et demandent de discuter tout usage commercial avec les auteurs.
2. Q. Zhang, S. Benito, S. Weber et M. Stricker (2025), [Raw kikuchi patterns and EDS elemental mapping data for multi-modal data-driven microstructure characterization](https://doi.org/10.5281/zenodo.17748462). Seul le fichier **20min_element_map_valid.csv** a été utilisé : une pastille de minerai de fer (hématite) réduite pendant 20 minutes. Aucune donnée de diffraction ne rentre dans ce test.
3. J. Kozlík (2024), [données expérimentales de l'article « Phase Composition of AlTiNbMoV, AlTiNbTaZr and AlTiNbMoCr Refractory Complex Concentrated Alloys »](https://doi.org/10.5281/zenodo.13834660), article de J. Kozlík et al. (2024), [Metallurgical and Materials Transactions A](https://doi.org/10.1007/s11661-024-07595-2). Fichier utilisé : **Fig10_EDS_AlTiNbMoCr_as-sintered.spd**.
4. T. Lam (2026), [données de « Open-Source Workflow for NMF to Discretized Standards-Based SEM-EDS Quantification »](https://doi.org/10.5281/zenodo.21299375), manuscrit soumis d'après la notice. Cartes utilisées : verre SRM 621, wollastonite, albite et orthose.
5. M. Knapek (2025), [données expérimentales sur un alliage Cr-Nb-Ti-Zr fabriqué par dépôt laser sous énergie dirigée](https://doi.org/10.5281/zenodo.15424511), publiées avec [cet article](https://doi.org/10.1016/j.mtcomm.2025.112951). Fichier utilisé : **EDS_Fig9b.h5**. Quatre fenêtres d'éléments et l'image électronique sont incluses dans l'appli ([example.js](../example.js)), valeurs inchangées. Les résultats sont dans le [README](../README.fr.md).

## Verre de composition certifiée

![Ca/Si comparé au certificat, et écart entre les blocs](standard.fr.png)

Le verre est le matériau de référence SRM 621. Son [certificat du NIST](https://tsapps.nist.gov/srmext/certificates/archives/621.pdf) donne 71,13 % de SiO₂, 10,71 % de CaO, 12,74 % de Na₂O, 2,76 % d'Al₂O₃ et 2,01 % de K₂O en masse, soit 0,1613 atome de Ca par atome de Si. Les cartes contiennent environ 14 coups par pixel, toutes énergies comprises. Seules les 128 lignes centrales de chaque carte sont utilisées, sur 1 024 pixels de large.

**L'incertitude est-elle juste ?** Le verre est homogène : les blocs ne devraient différer que par le bruit de comptage. Le tableau compare leur écart réel à l'incertitude annoncée, pour Ca/Si avec le fond retiré. On attend 1 et 95 %.

| Carte | Bloc | Utilisable | Écart réel / annoncé | À moins de 1,96 u |
|---|---|---:|---:|---:|
| Verre | 4 × 4 | 29,3 % | 0,683 | 97,5 % |
| Verre | 8 × 8 | 99,7 % | 1,006 | 94,4 % |
| Verre | 16 × 16 | 100 % | 1,022 | 93,9 % |
| Verre | 32 × 32 | 100 % | 0,969 | 94,5 % |
| Wollastonite | 4 × 4 | 100 % | 0,988 | 94,9 % |
| Wollastonite | 8 × 8 | 100 % | 0,979 | 94,9 % |

**Il ne faut pas lire une carte presque entièrement masquée.** Sur la première ligne, seuls 29,3 % des blocs passent. Ce sont ceux qui ont reçu plus de Ca par hasard : leur rapport médian vaut 1,40 fois le vrai. Des blocs plus grands règlent le problème.

**Le rapport est-il juste ?** RatioNaut donne un rapport de coups. Pour passer aux atomes, chaque rapport a été divisé par celui mesuré sur un minéral, puis multiplié par le rapport de sa formule idéale. Cette conversion est faite dans le script, pas par le programme principal.

| Rapport dans le verre | Minéral | Certifié | Fond retiré | Erreur | Erreur, fond laissé | Plage d'erreur, autres fenêtres |
|---|---|---:|---:|---:|---:|---:|
| Ca/Si | wollastonite | 0,1613 | 0,1602 ± 0,0008 | −0,7 % | +10,2 % | −1,1 à +1,6 % |
| K/Si | orthose | 0,0360 | 0,0365 ± 0,0005 | +1,1 % | +48,7 % | −2,1 à +1,7 % |
| Al/Si | orthose | 0,0457 | 0,0470 ± 0,0006 | +2,8 % | +65,0 % | +1,5 à +11,9 % |
| Al/Si | albite | 0,0457 | 0,0417 ± 0,0005 | −8,9 % | +49,9 % | −9,8 à −0,5 % |
| Na/Si | albite | 0,3473 | 0,3008 ± 0,0015 | −13,4 % | −13,3 % | −14,0 à −13,3 % |

Le ± ne contient que l'incertitude de comptage. La dernière colonne refait le calcul avec 30 à 60 autres choix de fenêtres pour les pics et le fond. Ca et K sortent bien. Al dépend du minéral et des fenêtres. Na est nettement trop bas, quelles que soient les fenêtres : l'absorption n'est pas corrigée, et la cause n'a pas été étudiée plus loin. Les minéraux sont naturels et leur formule idéale est une hypothèse : la notice ne donne pas leurs analyses. Un seul verre ne valide pas l'outil pour tous les matériaux.

## Alliage AlTiNbMoCr fritté

![Rapport Nb/Ti par blocs de 1, 2 et 4 pixels](counts.png)

La carte fait 256 × 200 pixels, avec 1 100 canaux d'un octet par pixel, de 10 eV chacun. Les pics tombent à un canal près sur les énergies de Nb Lα (2,17 keV), Mo Lα (2,29 keV) et Ti Kα (4,51 keV). Les coups sont additionnés sur 11 canaux centrés sur chaque pic. Le fond n'est pas retiré, et la fenêtre de Nb reçoit une part du pic voisin de Mo : dans le grain de molybdène, le vrai signal de niobium est donc encore plus faible que le nombre affiché.

| Fenêtre de 9 × 9 pixels | Nb | Ti | Mo | Nb/Ti |
|---|---:|---:|---:|---:|
| A, grain de niobium | 44,3 | 0,6 | 18,6 | 75 |
| B, grain de molybdène | 5,6 | 0,9 | 40,3 | 6,4 |
| C, alliage autour | 7,6 | 7,2 | 14,1 | 1,1 |

Coups moyens par pixel, fenêtres choisies à l'œil. Avec les limites par défaut, 0,3 % des pixels seuls passent, puis 69,1 % par blocs de 2 × 2 et 96,6 % par blocs de 4 × 4. L'animation du README est lissée (σ = 1,2 pixel) et l'échelle du rapport est logarithmique.

## Que peut-on vérifier ?

![Cartes O et Fe et leur rapport, sans lissage](zenodo-ratio.fr.png)

**Contrôle négatif sur l'import.** Le CSV comprend 131 670 coordonnées distinctes sur 495 × 266 positions, avec 14 variables élémentaires. Les sommes s'étendent de 99,999960 à 100,000036. Les valeurs sont normalisées, le fichier ne dit pas si elles sont massiques ou atomiques. Les grilles O et Si extraites sont refusées comme coups par le lecteur B. Les rapports descriptifs O/Fe et Si/Fe calculés directement et par la chaîne A concordent à une tolérance relative de 10⁻¹². Leurs médianes sont 0,06119 et 0,00718. Aucun modèle de Poisson n'a été appliqué à ces valeurs.

**Cartes couleur de Manchester.** Le canal bleu représente Al dans les fichiers fournis, le vert Ni et le rouge C. Pour Al/Ni, sans filtrage, 58 874 pixels sur 874 776 (6,73 %) ont un dénominateur non nul dans la carte rapide, contre 499 685 sur 870 620 (57,39 %) dans la lente. Dans les deux cas, la médiane parmi les rapports définis vaut zéro. Une intensité affichée nulle ne suffit pas à démontrer l'absence de Ni ou Al.

![Part des pixels où Ni affiché est non nul, acquisitions rapide et lente](zenodo-coverage.fr.png)

**Hypothèse de lecture du brut.** Les tailles de fichiers sont compatibles avec 1 024 plans, en octets non signés pour Fast et en entiers non signés 16 bits petit-boutistes pour Slow. Lecture par lignes, plan spectral après plan spectral. On retrouve les mêmes pics intégrés et des structures spatiales cohérentes. Sur blocs 16 × 16, les corrélations entre les sommes de canaux 312–322 et le rendu Al atteignent 0,993 et 0,999, celles entre 69–79 et C, 0,980 et 0,995. Ces corrélations ne calibrent pas les énergies. Les notices consultées ne suffisent pas à certifier l'encodage, le temps actif, les corrections constructeur et le caractère indépendant des coups. Aucune décision chimique ou carte de significativité n'est produite sur ces cubes.

Les totaux décodés sont 293 141 et 4 757 017, soit 0,3351 et 5,4639 par pixel sur l'ensemble des plans. Les grilles diffèrent, aucune correspondance pixel à pixel ni comparaison causale de durée n'est supposée. Les bandes expérimentales sont désignées par leur indice central, à ±5 canaux inclus, indexation depuis zéro. Les centres 23, 74, 124, 191 et 317 ont été choisis après inspection des spectres intégrés. L'analyse est exploratoire.

## La variation locale prédit-elle des événements réservés ?

![Surface retenue et gain prédictif du modèle local selon la taille des blocs](zenodo-prediction.fr.png)

Pour chaque bloc, on partage aléatoirement les entiers de chaque bande par tirage binomial de probabilité 1/2. Le premier lot sélectionne les blocs admissibles selon les effectifs et l'incertitude usuels. Il sert à prédire la part X/(X+Y) dans le second lot. Le modèle local utilise la proportion de chaque bloc, le modèle uniforme utilise les sommes sur tous les blocs retenus. Les deux sont évalués sur les mêmes événements réservés. Pour la part prédite p et les sommes réservées a, b, la perte est −Σ[a ln p + b ln(1−p)] / Σ(a+b). Le gain en nats par événement vaut perte uniforme moins perte locale. Un gain positif favorise le modèle local. Le JSON fournit aussi le gain sur une permutation des proportions locales.

| Acquisition | Bandes | Bloc | Surface retenue en apprentissage | Gain moyen | Partages avec gain positif |
|---|---|---|---:|---:|---:|
| Fast | 124/191 | 32 × 32 | 59,98 % | −0,00519 | 0/32 |
| Slow | 124/191 | 8 × 8 | 56,59 % | −0,00324 | 0/32 |
| Slow | 124/191 | 16 × 16 | 72,84 % | +0,00859 | 32/32 |
| Slow | 124/191 | 32 × 32 | 89,58 % | +0,00931 | 32/32 |
| Fast | 317/191 | 32 × 32 | 6,73 % | +0,08632 | 32/32 |
| Slow | 317/191 | 32 × 32 | 88,96 % | +0,47671 | 32/32 |

**Le bilan dépend du couple et de l'échelle.** Même sur Fast, la seconde paire bat le modèle uniforme dans une petite partie du champ. La première paire échoue malgré une couverture supérieure. Une étiquette globale de qualité serait trompeuse.

Le partage évalue la répétabilité interne conditionnelle à une seule réalisation. Sous un processus de Poisson, l'amincissement aléatoire produit deux processus indépendants avant conditionnement sur le total. Les 32 partages réutilisent les mêmes événements, sans constituer 32 expériences. Aucune valeur p n'en est tirée. Les bandes ont été sélectionnées sur les données intégrées et les blocs retenus changent avec la taille. La comparaison reste descriptive. Des artefacts de relief, fond ou saturation peuvent être reproductibles. Ni la justesse chimique ni la résolution physique ne sont démontrées.

## Reproduction

`python open_data/external.py --download` puis, hors ligne, `python open_data/external.py`. Empreintes SHA-256 et tailles épinglées dans [external.py](../open_data/external.py). Aucun traitement du contenu exécutable. Extraction des membres nommés en mémoire par bsdtar (sous Windows, le tar.exe du système). Fichiers téléchargés d'environ 82 Mo et lecture décompressée séquentielle de 2,68 Go. Graine 20261218, 32 partages, blocs de 8, 16 et 32. Le masque complet avant partage est également contrôlé sur les blocs de côté 1, 4, 8, 16 et 32 par une formule indépendante. Aucun ajustement des seuils sur les archives publiques.

Le test sur le verre est à part, parce qu'il télécharge 1,25 Go : `python open_data/standards.py --download`.
