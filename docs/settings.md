# Settings

*English · [Français](settings.fr.md)* · [Back to README](../README.md)

Each analysis is described by a JSON file. Start from a template in [examples](../examples). Field names are in French.

## Required

| Field | Meaning |
|---|---|
| `niveau` (level) | `"A"` for images, `"B"` for raw counts |
| `cartes` (maps) | one name per element, with its `fichier` (file path from the project folder) |
| `rapports` (ratios) | list of ratios, `x` divided by `y` |
| `canal` (channel) | colour images only: `R`, `G`, `B` or `luminance` (`gris` for a single plane) |

## Optional

| Field | Default | Meaning |
|---|---|---|
| `bloc` (block) | 1 | groups pixels into squares of this side: sum of counts, mean of images |
| `sigma` | 0 | Gaussian smoothing, in pixels, after grouping. Same on both maps |
| `min_effectif` | 10 | minimum effective counts in each map, (signal)² / variance |
| `max_relatif` | 0.35 | maximum relative uncertainty of the ratio |
| `seuil` (threshold) | none | ratio to exceed. Choose it for each pair, before looking at the maps |
| `pixel_um` | none | pixel size in µm, for the scale bar |
| `matrice` (matrix) | none | black and white image of the reference area, to report its median |
| `dy_dx` | `[0, 0]` | per map, shift to correct in whole pixels (down, right) |
| `fond`, `facteur` | none | per count map, independent background file and its factor |
| `separateur` | comma | CSV: semicolon or tab also possible |
| `max_carte` | automatic | top of the colour scale. Changes no calculation |
| `hist_classes` | 50 | number of histogram bars |
| `synthetique` | `false` | `true` for simulated data, which is then labelled everywhere |

The limits of 10 counts and 35 % are practical choices. They remove ratios that are too uncertain, without guaranteeing a confidence level.

## Test against a threshold

With raw counts, the report can tell where the ratio is really above or below the threshold. The test stays locked until the five conditions in `verification` are set to `true`: see the [guide](guide.md).

| `audit.py` option | Default | Meaning |
|---|---|---|
| `--minimum` | 0.50 | flags maps where less than half can be used |
| `--target` | 0.90 | usable share regarded as extensive |
| `--alpha` | 0.05 | maximum risk of at least one false decision per field |
| `--readings` | 1 | number of planned readings of the same field, set in advance |
| `--lang` | `en` | language of the figures, report and tables: `en` or `fr`. Also works with `edx.py` |

## Figures

PNG at 450 dpi and PDF, 90 and 190 mm wide. Cividis palette, hidden pixels in light grey, no display smoothing. The scale bar only appears when `pixel_um` is given.
