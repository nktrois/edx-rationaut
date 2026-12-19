"""Interface language: English by default, French with --lang fr. The code holds the French texts."""

ACTIVE = "en"

EN = {
    # names and labels
    "SYNTHETIQUE": "SYNTHETIC",
    "_sur_": "_over_",
    "resultats_": "results_",
    "statistiques": "statistics",
    "controle": "check",
    "bilan": "report",
    "rapport": "ratio",
    "incertitude": "uncertainty",
    "histogramme": "histogram",
    # figures
    "coups": "counts",
    "qualitatif": "qualitative",
    "Médiane": "Median",
    "Seuil": "Threshold",
    "Aucun pixel valide": "No valid pixel",
    " (coups / coups)": " (counts / counts)",
    " (unités arbitraires)": " (arbitrary units)",
    "Pixels valides": "Valid pixels",
    "Gris = exclu   ·   {} valides": "Grey = excluded   ·   {} valid",
    "Seuil {:g} · blocs {} × {} · coups sans lissage\nNoir < seuil   ·   Gris indécis   ·   Rouge > seuil":
        "Threshold {:g} · {} × {} blocks · counts, no smoothing\nBlack < threshold   ·   Grey undecided   ·   Red > threshold",
    # run messages
    "1 Y≤0 | 2 X≤0 (B) | 4 X insuffisant | 8 Y insuffisant | 16 u/R excessif":
        "1 Y≤0 | 2 X≤0 (B) | 4 X too low | 8 Y too low | 16 u/R too high",
    "Niveau ": "Level ",
    " qualitatif": " qualitative",
    " coups, sans conversion en concentration": " counts, not converted to concentration",
    "Bloc {}, sigma {} px de sortie": "Block {}, sigma {} output px",
    "X,Y>0, N_eff ≥ {} sur chaque voie, u/R ≤ {}": "X,Y>0, N_eff ≥ {} in each map, u/R ≤ {}",
    "Vérifier manuellement le recalage. Absorption, fluorescence et recouvrements de raies non corrigés.":
        "Check the alignment by eye. Absorption, fluorescence and overlapping lines are not corrected.",
    "entrée utilisateur": "user input",
    "Modèle de comptage non attesté. Incertitudes et masque exploratoires uniquement.":
        "Counting model not confirmed. Uncertainties and mask are exploratory only.",
    "{} : 65535 coups, saturation possible": "{}: 65535 counts, possible saturation",
    "Aucune ROI de matrice, médiane de matrice indéterminée": "No matrix area given, matrix median not computed",
    " : aucun fond retiré par cet outil. Le continuum peut biaiser le rapport, surtout aux faibles signaux.":
        ": background not removed by this tool. It can bias the ratio, especially for weak signals.",
    " : alignement à contrôler (estimation indicative, aucun décalage automatique)":
        ": check the alignment (rough estimate, nothing is shifted automatically)",
    " : fraction de matrice valide {}. La sélection peut biaiser la médiane et les fractions.":
        ": valid share of the matrix {}. Selection can bias the median and the fractions.",
    " : aucune donnée de matrice exploitable": ": no usable matrix data",
    " : aucun pixel valide": ": no valid pixel",
    # report
    "Aucune zone valide": "No valid area",
    "Couverture faible": "Low coverage",
    "Couverture partielle": "Partial coverage",
    "Couverture étendue": "Wide coverage",
    "Qualitatif uniquement": "Qualitative only",
    "Aucun rapport défini": "No defined ratio",
    "Diagnostic exploratoire uniquement": "Exploratory diagnosis only",
    "Alignement à vérifier sur des repères communs": "Check the alignment on common features",
    "Canal constant, vérifier signal et export": "Constant map, check the signal and the export",
    "Canaux identiques, vérifier la sélection": "Identical maps, check the selection",
    "Saturation 16 bits possible, test suspendu": "Possible 16-bit saturation, test suspended",
    "Matrice non évaluée": "Matrix not evaluated",
    "Matrice incomplète, risque de sélection": "Incomplete matrix, selection risk",
    "Fond non retiré sur au moins une voie": "Background not removed in at least one map",
    "Image, précision inconnue": "Image, unknown precision",
    "Saturation possible": "Possible saturation",
    "Fond soustrait": "Background subtracted",
    "Seuil non défini": "No threshold set",
    "Seuil positif requis": "Positive threshold required",
    "Hypothèses non attestées : ": "Assumptions not confirmed: ",
    "Canal constant à vérifier": "Constant map to check",
    "Voies identiques": "Identical maps",
    "{} rapports · {} erreurs de lecture": "{} ratios · {} reading errors",
    "{} rapports {} erreurs": "{} ratios {} errors",
    """<p><strong>La couverture mesure la surface qui passe les critères de comptage.</strong>
    Une forte couverture ne garantit ni la qualité du recalage ni une composition exacte.
    En A, seule la lecture qualitative est disponible. En B, vérifier les spectres, le fond,
    la saturation, le relief et les conditions d’acquisition avant interprétation.</p>""":
        """<p><strong>Coverage is the share of the area with enough counts.</strong>
    High coverage does not prove that the maps are aligned or that the composition is exact.
    Level A only allows a qualitative reading. At level B, check the spectra, background,
    saturation, relief and acquisition conditions before interpreting.</p>""",
    "Décisions sur les coups par bloc avant lissage et avant masque. Sous hypothèses attestées, borne du risque de fausse décision de {} par champ sous les hypothèses du modèle, pour les seuils fixés à l’avance et jusqu’à {} lecture(s) planifiée(s) par champ. Cliquer sur une carte pour l’ouvrir.":
        "Decisions use the counts in each block, before smoothing and masking. If the confirmed assumptions hold, the risk of at least one false decision per field is at most {}, for thresholds set in advance and up to {} planned reading(s) per field. Click a map to open it.",
    "Erreur": "Error",
    "Décision sous le modèle de comptage": "Decision under the counting model",
    "bloc": "block",
    "Couverture native {} → après traitement <b>{}</b>": "Native coverage {} → after processing <b>{}</b>",
    "Matrice exploitable {}": "Usable matrix {}",
    "Incertitude relative médiane sur les seuls valides {}": "Median relative uncertainty, valid pixels only {}",
    "Rapport calculable sur {} des pixels. Précision inconnue.": "Ratio defined on {} of the pixels. Unknown precision.",
    "Test indisponible · ": "Test not available · ",
    "Seuil {} · au-dessus {} · au-dessous {}": "Threshold {} · above {} · below {}",
    "Indécis {}": "Undecided {}",
    "Grille conservée {}": "Grid kept {}",
    # errors
    "Chemin hors dossier interdit": "Files must be inside the project folder",
    "Exporter une seule carte non tournée": "Export a single map, not rotated",
    "B exige un TIFF gris 16 bits non signé ou un CSV de coups": "Level B needs an unsigned 16-bit grey TIFF or a CSV of counts",
    "Canal transparent ambigu": "Ambiguous transparent channel",
    "Choisir R, G, B ou luminance pour chaque carte couleur": "Choose R, G, B or luminance for each colour map",
    "Canal incompatible avec une carte grise": "This channel does not apply to a grey map",
    "Mode image non pris en charge": "Unsupported image mode",
    "Format non pris en charge pour ce niveau": "Unsupported format for this level",
    "Plan 2D fini positif ou nul requis": "A 2D map of finite values, zero or above, is required",
    "Comptages entiers requis": "Counts must be whole numbers",
    "Masque de matrice binaire requis": "The matrix mask must be black and white",
    "Valeur numérique hors domaine": "Number out of range",
    "Champs autorisés : {}": "Allowed fields: {}",
    "Attestation booléenne exigée pour {}": "true or false required for {}",
    "Niveau A ou B et booléen requis": "niveau must be A or B, synthetique true or false",
    "{} : entier positif requis": "{}: positive whole number required",
    "cartes doit être un objet, rapports une liste": "cartes must be an object, rapports a list",
    "Séparateur CSV incorrect": "Wrong CSV separator",
    "Identifiants simples et distincts requis": "Map names must be simple and all different",
    "Aucun canal en B": "No channel at level B",
    "Nom du fond vide": "Empty background file name",
    "Fond réservé à B": "Background is for level B only",
    "Facteur sans fond": "Factor given without a background",
    "Couple invalide ou dupliqué": "Invalid or repeated pair",
    "Aucun rapport demandé": "No ratio requested",
    "Déclarer synthetique=true": "Set synthetique to true",
    "Comptages ou fonds réutilisés à l'identique, indépendance à vérifier":
        "The same counts or background are used twice, check that they are independent",
    "Dimensions incompatibles": "The maps do not have the same size",
    "Conditions du test incorrectes": "Wrong test conditions",
    "Coups entiers non négatifs requis": "Counts must be whole numbers, zero or above",
    "Étiquetage SYNTHÉTIQUE requis": "Simulated data must be labelled: set synthetique to true",
    "Fichier B répété, indépendance à contrôler": "The same count file is used twice, check independence",
    "Export en cours d'écriture, reprendre sur un instantané fermé": "The file is still being written, try again once it is closed",
    "Nombre de lectures entier positif requis": "The number of readings must be a positive whole number",
    "Exiger 0 < minimum < cible ≤ 1 et 0 < alpha < 1": "Required: 0 < minimum < target ≤ 1 and 0 < alpha < 1",
    "Aucune configuration JSON": "No JSON configuration",
    "Marquage SYNTHÉTIQUE incohérent": "The simulated data label does not match the configuration",
    "Décalages [dy,dx] entiers requis": "Shifts [dy,dx] must be whole numbers",
    "Aucun recouvrement": "The maps do not overlap",
    "Bloc trop grand": "Block too large",
    "Fond interdit sur une image": "No background on an image",
    # simulated figures
    "  ·  B  ·  espérances normalisées en matrice, sans bruit": "  ·  B  ·  expected values normalised in the matrix, no noise",
    "  ·  B  ·  sans bruit": "  ·  B  ·  no noise",
    "O seul": "O alone",
    "O/Fe, facteur commun": "O/Fe, common factor",
    "O/Fe, absorption distincte": "O/Fe, different absorption",
    "Signal / référence plane": "Signal / flat reference",
    "  ·  B  ·  Si/Fe  ·  40 champs par niveau": "  ·  B  ·  Si/Fe  ·  40 fields per level",
    "  ·  B  ·  Si/Fe  ·  40 champs": "  ·  B  ·  Si/Fe  ·  40 fields",
    "Disque de rayon 4 px détecté": "Disc of radius 4 px found",
    "Disque 4 px détecté": "4 px disc found",
    "Matrice exploitable": "Usable matrix",
    "Fe nominal (coups / pixel)": "Nominal Fe (counts / pixel)",
    "brut": "raw",
    "sigma1": "sigma 1",
    "sigma2": "sigma 2",
    "bloc2": "2 × 2 blocks",
    "bloc4": "4 × 4 blocks",
}

# Column names of the CSV tables.
COLUMNS = {
    "nature": "origin", "niveau": "level", "rapport": "ratio", "champ": "field", "avis": "verdict", "bloc": "block",
    "sigma": "sigma", "n_blocs": "n_blocks", "seuil": "threshold", "M": "M", "figure": "figure",
    "n_total": "n_total", "n_valides": "n_valid", "fraction_valide": "valid_fraction",
    "mediane_globale": "overall_median", "n_matrice": "n_matrix", "n_matrice_valides": "n_matrix_valid",
    "mediane_matrice": "matrix_median", "mediane_matrice_avant_masque": "matrix_median_before_mask",
    "couverture_matrice": "matrix_coverage", "n_enrichis": "n_above_threshold",
    "fraction_parmi_valides": "fraction_of_valid", "fraction_detectee_champ": "fraction_of_field",
    **{f"n_code_{k}": f"n_code_{k}" for k in (1, 2, 4, 8, 16)},
    "fraction_grille_conservee": "grid_fraction_kept", "couverture_native": "native_coverage",
    "couverture_traitee": "processed_coverage", "fraction_definie_A": "defined_fraction_A",
    "mediane_u_rel_valides": "median_relative_u_valid", "au_dessus": "above", "en_dessous": "below",
    "indecis": "undecided", "test_suspendu": "test_suspended", "decalage_indicatif": "estimated_shift",
    "alertes": "warnings"}


def choisir(code):
    global ACTIVE
    if code not in ("en", "fr"):
        raise ValueError("en / fr")
    ACTIVE = code


def tr(texte):
    return EN.get(texte, texte) if ACTIVE == "en" else texte


def colonnes(rows):
    """Same rows, with the column names of the active language."""
    return [{COLUMNS.get(k, k): v for k, v in r.items()} for r in rows] if ACTIVE == "en" else rows
