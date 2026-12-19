# Méthodes et limites

*[English](methods.md) · Français* · [Retour au README](../README.fr.md)

Tous les chiffres de cette page viennent de simulations, refaites par les scripts du dossier [simulations](../simulations). Pour les mesures réelles, voir les [essais sur données ouvertes](open_data.fr.md).

## 1. Portée et calcul

**A, image exportée.** Le rapport divise deux codes de couleur ou de gris après traitement identique. Un gain automatique par élément, une palette non linéaire ou un écrêtage changent les rapports. Comparer seulement des rendus documentés. Aucune incertitude Poisson. Les zéros de Y sont gris.

**B, coups bruts.** Sur chaque voie, une fenêtre brute P peut être corrigée à l'aide d'une fenêtre de fond indépendante F. Pour un facteur α connu, le signal net est S = P − αF et sa variance estimée vaut P + α²F. Sans fond fourni, le continuum reste dans le rapport. Un fond additif peut créer ou atténuer un contraste. Des pixels négatifs après soustraction restent dans les sommes, sans écrêtage. Les sommes de blocs précèdent le filtre. Pour des poids gaussiens normalisés w, la variance filtrée vaut Σ wᵢ² Vᵢ, y compris au bord. La propagation au premier ordre donne

**R = X/Y** et **u²(R) ≈ Vx/Y² + X² Vy/Y⁴**.

Cela suppose des comptages de Poisson indépendants sur pixels et fenêtres, à exposition comparable. Il manque la covariance si les fenêtres se recouvrent, si un même fond est partagé ou si les cartes ont déjà été filtrées ou déconvoluées. Le code refuse les fichiers B répétés à l'identique, sans pouvoir certifier leur indépendance réelle. Le filtre corrèle les sorties voisines. Un nombre de pixels ne vaut pas un nombre d'essais indépendants.

**Masque B.** Conserver simultanément X et Y strictement positifs, X²/Vx et Y²/Vy au moins égaux à 10, u/R au plus égal à 0,35. Sans traitement ni fond, les effectifs correspondent aux coups. Les zéros n'ont pas d'incertitude relative exploitable. Les NPZ gardent le rapport avant masque quand il est défini, le rapport masqué, les variances, les effectifs et les motifs cumulables (1 Y non positif, 2 X non positif en B, 4 et 8 effectif insuffisant, 16 incertitude excessive). Un pixel gris reste inconnu. Le masque contrôle la précision estimée, sans test de significativité ni correction des comparaisons multiples. La fraction détectée sur le champ inclut les pixels masqués dans le dénominateur, celle parmi les valides les omet. Aucune ne corrige le biais de sélection.

## 2. Essais sur cartes simulées

Grille 96 × 128. Fractions idéales Fe, Cr, Si, O en matrice (78, 18, 1,5, 2,5 %) et dans trois disques (50, 10, 15, 25 %). Rayons 4, 9 et 16 pixels. Par construction, réponse identique par unité de fraction. Les espérances sont n × fraction × G / 0,78, avec G = (0,65 + 0,70 x/127) multiplié par 0,54 sous une limite sinusoïdale, sinon par 1. Les coups réels varient donc spatialement. La matrice de contrôle est distante de plus de 9 pixels des disques. Ces fractions sont des paramètres du générateur sans étalonnage chimique. [Code](../simulations/simulate.py).

### Relief et décalage

![Variation simulée du signal selon le modèle de relief](simulated-relief.fr.png)

Sur les espérances sans bruit, le coefficient de variation spatial de O seul est de **35,72 %**. Celui de O/Fe tombe à **0 %** avec le facteur commun, résultat algébrique attendu. Une transmission supplémentaire sur O, linéaire de 0,45 à 1 selon G, laisse **22,20 %** de variation et un biais moyen de **−32,16 %**. Un décalage horizontal de deux pixels du seul dénominateur laisse **6,39 %** de variation même sans absorption différentielle. Les deux premières colonnes sont exclues de ce contrôle.

Confirmation avec bruit, filtre σ = 1 et 40 réalisations par cas. À 500 coups nominaux sur Fe, le biais moyen de O/Fe dans la matrice valide passe de +0,06 % à −32,35 % avec absorption différentielle. Augmenter les coups ne résout pas ce biais. À 20 coups, le cas commun lui-même atteint +29,73 % avec seulement 12,49 % de matrice valide.

### Détection et taille

![Même champ simulé : rapport brut, après masque, après lissage puis masque](simulated-mask.fr.png)

Sept niveaux nominaux Fe (5, 10, 20, 50, 100, 200 et 500), 40 champs de bruit indépendants par niveau, géométrie fixe, mêmes tirages pour chaque traitement. Un disque est retrouvé si au moins la moitié de son empreinte connue est valide et dépasse strictement 0,10 en Si/Fe ou 0,18 en O/Fe. Les blocs sont reprojetés sur leur empreinte. C'est un test de recouvrement à position connue, sans recherche aveugle d'objets.

**Premier niveau testé de Fe en coups/pixel** où chaque taille est retrouvée dans au moins 36 champs sur 40. La colonne de droite de chaque paire exige aussi une couverture moyenne de matrice ≥ 90 %. Ces critères servent seulement à comparer les traitements.

| Traitement | Si, détection | Si, avec couverture | O, détection | O, avec couverture |
|---|---:|---:|---:|---:|
| Brut | 200 | non atteint | 100 | non atteint |
| Gaussien σ = 1 | 20 | 200 | 10 | 100 |
| Gaussien σ = 2 | 5 | 50 | 5 | 20 |
| Blocs 2 × 2 | 50 | 500 | 50 | 200 |
| Blocs 4 × 4 | 10 | 100 | 10 | 50 |

À 5 coups, σ = 2 retrouve chaque disque Si dans 40/40 champs mais ne conserve que **0,75 %** de la matrice. Une réussite de 40/40 donne une borne basse binomiale exacte bilatérale à 95 % d'environ 91,2 % pour cette géométrie. Ni la morphologie ni le contraste réels ne sont connus.

Pour isoler l'effet géométrique, on mesure sans bruit le diamètre équivalent 2√(aire/π) de Si au même seuil par rapport au disque pixellisé. Avec σ = 2, les erreurs sont **−1,03 %, +4,64 % et +3,21 %** par rayon croissant. Le bloc 2 × 2 augmente le plus petit diamètre de 3,02 %. Résultats sensibles au placement des blocs et au seuil. Aucune fonction d'étalement du microscope n'est simulée.

### Faux enrichissements et incertitude

Contre-épreuve sur 100 champs par condition, en matrice éloignée des interfaces. À 50 coups de Fe, en Cr/Fe brut avec seuil 0,45, les faux dépassements passent de **3,03 % à 1,09 % de toute la matrice**. Seuls **32,17 %** de ses pixels restent valides. Parmi eux, **3,38 %** dépassent le seuil. La moyenne des médianes de champ monte de 0,2271 à **0,2661** pour une vérité de 0,2308. À 200 coups, elle vaut 0,2300 après sélection et la couverture atteint 99,73 %. La sélection peut favoriser les fluctuations positives du numérateur. D'où les colonnes avant/après et les alertes dans le traitement.

Pour un rapport homogène de 0,2, 5 000 fenêtres indépendantes 9 × 9 par niveau, σ = 1, avant masque, à 50 coups Fe, l'écart-type empirique au centre vaut 0,01966 contre u moyen 0,01951. Au coin, 0,03122 contre 0,03129. À 5 coups, l'intervalle symétrique R ± 1,96 u ne couvre la vérité que dans 88,2 % des fenêtres au coin, les valeurs indéfinies comptant comme échecs. L'approximation est fragile aux très faibles coups.

## 3. Limites expérimentales

- Un rapport élevé peut venir d'un déficit local de Fe. Examiner séparément X et Y. La sensibilité, l'absorption, la fluorescence et la géométrie varient selon les raies. Les raies K de O et Si, moins énergétiques que Fe K, peuvent être davantage absorbées. Une coupe polie réduit le problème géométrique sans rendre le rapport quantitatif.
- Contrôler dans les spectres les recouvrements possibles, notamment Cr Kβ avec Mn Kα et Si K avec W M. Le logiciel n'effectue aucune séparation de raies. Voir [SEM Q&A, p. 34](https://www.stcloudstate.edu/cmia/_files/documents/sem-qa.pdf#page=34) et [MyScope, identification des pics](https://myscope.training/EDS_X_ray_peak_identification).
- L'ordre de grandeur documentaire d'environ 1 µm en cartographie X de matériau massif [1] peut couvrir de nombreux pixels. Il dépend des conditions d'acquisition. La barre représente le pas de l'image. Le lissage ne donne aucune information nouvelle sous le volume d'interaction.
- La corrélation de phase a signalé de faux décalages entre cartes parfaitement alignées de contrastes chimiques différents. La translation reste manuelle et entière. Aucune correction de distorsion. Le banc interne couvre PNG RGB, masque gris, TIFF 16 bits et CSV simulés. BMP, palettes de constructeurs, fonds réels et acquisition instrumentale restent à vérifier. Pas de lecture native Oxford ou Bruker. Exporter une grille de coups documentée.

## 4. Outils proches

[ImageJ](https://imagej.net/ij/docs/menus/process.html) divise deux images pixel par pixel, [HyperSpy](https://hyperspy.org/hyperspy-doc/current/user_guide/signal/generic_tools.html) aussi, et [eXSpy](https://exspy.readthedocs.io/en/latest/user_guide/eds.html) extrait les intensités à partir des spectres. Le principe du rapport n'est donc pas nouveau. RatioNaut ajoute la séparation entre images et coups bruts, l'incertitude suivie jusque dans le lissage, et la part de carte perdue par le masque. Pour corriger le relief [2] ou obtenir des compositions à partir des spectres [3], il faut d'autres méthodes.

1. J. J. Friel et C. E. Lyman (2006). [X-ray mapping in electron-beam instruments](https://doi.org/10.1017/S1431927606060211). DOI 10.1017/S1431927606060211.
2. D. E. Newbury (2004, année du fascicule). [Quantitative electron probe microanalysis of rough targets: Testing the peak-to-local background method](https://doi.org/10.1002/sca.4950260302). DOI 10.1002/sca.4950260302.
3. D. E. Newbury et N. W. M. Ritchie (2013). [Elemental mapping of microstructures by scanning electron microscopy-energy dispersive X-ray spectrometry (SEM-EDS): extraordinary advances with the silicon drift detector (SDD)](https://doi.org/10.1039/C3JA50026H). DOI 10.1039/C3JA50026H.

## 5. Contrôle du risque par champ

Le masque et le test répondent à deux questions différentes. Le test utilise **tous** les blocs disjoints de la grille, avant lissage et sans présélection sur le rapport observé. Pour deux sommes de Poisson indépendantes X et Y, au rapport limite t de leurs espérances, X conditionnellement à X+Y=n est binomial de paramètres n et t/(1+t). Cela découle directement du quotient de la probabilité jointe par la probabilité de la somme. Voir la section 2 de K. Krishnamoorthy et J. Thomson (2004), [A more powerful test for comparing two Poisson means](https://doi.org/10.1016/S0378-3758(02)00408-1). On emploie ici le test conditionnel classique discuté dans cet article.

Chaque queue est comparée à α/(2M) avec M = nombre de blocs × nombre de rapports demandés × nombre de lectures prévues. Par l'inégalité de l'union, le risque d'au moins une décision directionnelle erronée par champ est au plus α sous le modèle et pour des analyses préspécifiées. Les champs du lot sont traités séparément. La correction est conservatrice. À somme nulle, aucune décision. Les NPZ stockent −1, 0, +1 et la plus petite probabilité de queue multipliée par 2M, plafonnée à 1. Elle ne donne pas une probabilité que l'hypothèse soit vraie.

Dans les simulations de référence à seuil 0,25 (espérances 25 et 100), 70 champs sur 2 000 ont au moins une décision erronée parmi 256 pixels. La fréquence observée vaut 3,50 % avec intervalle binomial exact à 95 % de 2,74 à 4,40 %. Un second calcul indépendant vérifie la sensibilité aux hypothèses. Les paramètres illustrent des cas de défaillance et ne représentent aucun appareil réel. Graine 637901 et 2 000 champs par scénario.

| Scénario simulé | Champs avec au moins une décision |
|---|---:|
| Poisson indépendant à la frontière | 52/2000 (2,60 %) |
| Facteur commun uniforme entre 0,25 et 1,75 | 62/2000 (3,10 %) |
| Chaque événement enregistré deux fois, espérance conservée | 1 676/2000 (83,80 %) |
| Gain différentiel gamma de forme 10 et échelle 0,1 sur X | 1 998/2000 (99,90 %) |

Le double comptage invalide la loi de Poisson et entraîne des erreurs statistiques. Dans le dernier scénario, le rapport des espérances observées change effectivement selon le gain local. Le test détecte cette différence de signal même avec un rapport de composition constant. Il serait faux de compter ces décisions comme des erreurs de niveau du test sur les intensités. Ces scénarios motivent les attestations dans le JSON, la distinction entre images et coups ainsi que l'absence de score de certitude chimique.

