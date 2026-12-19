<p align="center"><img src="docs/logo.svg" width="140" alt="EDX RatioNaut logo"></p>

<h1 align="center">EDX RatioNaut</h1>

<p align="center"><strong>Divide two EDX element maps, and see which pixels of the result you can trust.</strong></p>

<p align="center">English · <a href="README.fr.md">Français</a></p>

<p align="center">
  <a href="https://github.com/nktrois/edx-rationaut/actions/workflows/tests.yml"><img alt="tests" src="https://github.com/nktrois/edx-rationaut/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.11" src="https://img.shields.io/badge/python-3.11-b5371f">
  <img alt="MIT" src="https://img.shields.io/badge/license-MIT-b5371f">
</p>

<h3 align="center"><a href="https://nktrois.github.io/edx-rationaut/">▶ Open the app</a></h3>

<p align="center">Nothing to install. Your maps never leave your computer.</p>

<p align="center"><img src="docs/app.webp" width="900" alt="The app on a Cr-Nb-Ti-Zr alloy: element thumbnails, Cr/Nb ratio map split by a threshold, chromium-rich particles filled in red, histogram and statistics"></p>

## Use it in a minute

1. **Drop your maps**, one file per element, all from the same area. Coloured PNG exports work, raw counts are better. No maps at hand? Click **Example**.
2. **Pick two elements**: *Top* for the one you care about, *Bottom* for the one you compare it with. Names come from the file names, click one to correct it.
3. **Clean up.** Group pixels when there are too few counts. With pictures, crop the printed scale bar and hide the holes.
4. **Measure a phase.** In the *Phase* tab, pick what to threshold (the ratio, one element or the electron image) and move the slider until red covers the phase. You get its share of the surface, the number of particles and their size.
5. **Export** the figure (PNG, SVG) and the settings.

To use it offline, download this repository (**Code › Download ZIP**) and open `index.html`.

## A real example: how much of this alloy is particles?

The **Example** button loads raw counts from a Cr-Nb-Ti-Zr alloy, published by M. Knapek. The particles hold more chromium and less niobium than the alloy around them, so Cr/Nb separates the two clearly: 1.26 inside, 0.13 outside.

| | Surface covered by particles |
|---|---:|
| Cr/Nb ratio, automatic threshold (0.654) | 13.2 % |
| Electron image, automatic grey threshold | 14.3 % |

Both come from the *Phase* tab, with pixels grouped 2 × 2 and the Otsu automatic threshold. The two results agree on 98.7 % of the pixels. The threshold matters: moving it from 0.4 to 0.9 changes the result from 15.0 to 11.7 %, mostly because of particle edges. This is a share of the surface on one field, not a weight fraction, and it does not name the phase. Inside the particles, the ratio varies by 0.132 from pixel to pixel, for an announced uncertainty of 0.124.

<p align="center"><img src="docs/app-figure.webp" width="520" alt="Exported figure: particles in red, 50 µm scale bar and histogram"></p>

## Why not just look at the ratio?

<p align="center"><img src="docs/division.webp" width="830" alt="Niobium map, titanium map, then their ratio. Niobium grain A: 44.3, 0.6, ratio 75. Molybdenum grain B: 5.6, 0.9, ratio 6.4. Alloy C: 7.6, 7.2, ratio 1.1"></p>

<p align="center"><sub>A metal alloy, <b>AlTiNbMoCr</b>, made from mixed powders and sintered. <b>A</b>: niobium grain. <b>B</b>: molybdenum grain. <b>C</b>: the alloy around them. Numbers are mean X-ray counts per pixel, then their ratio.</sub></p>

**Grain B lights up on the Nb/Ti map, yet it gives fewer niobium counts than the alloy around it.** It is molybdenum, with almost no titanium: dividing by almost nothing makes it bright. A ratio map alone would mislead you, so RatioNaut always goes back to the two original maps.

## Enough counts, or not?

<p align="center"><img src="docs/counts.png" width="830" alt="Same Nb/Ti map with pixels grouped by 1, 2 and 4. Share of the map with enough counts: 0, 69 and 97 percent"></p>

A pixel with three counts gives a ratio, just not one worth reading. With raw counts, RatioNaut works out the uncertainty of every ratio and hides the pixels that do not have enough. On this alloy, almost no single pixel passes. Grouped 2 × 2, the two grains stay hidden because they hold so little titanium. Grouped 4 × 4, 97 % of the map can be read, with less detail. (The 1 × 1 panel shows the ratios before hiding.)

## Checked on a known glass

<p align="center"><img src="docs/standard.png" width="830" alt="Ca/Si in a NIST glass: certified 0.161, background removed 0.160, background left in 0.178. Spread between blocks matches the announced uncertainty"></p>

This is a reference glass whose composition is certified by NIST. RatioNaut counts X-rays, so the count ratio was first converted to atoms with a mineral of known formula, wollastonite. **With the background removed, Ca/Si comes out within 1 % of the certificate. With the background left in, it is 10 % too high.** The spread between blocks also matches the announced uncertainty. [Full results, including the less good ones](docs/open_data.md#glass-of-certified-composition).

## Command-line tools

The Python scripts do the same calculation on many maps at once, with a background map, an alignment check and a full report.

```bash
pip install -r requirements.txt
python simulations/simulate.py
python audit.py examples/simulated.json
```

This builds simulated maps and a report you open in your browser. Add `--lang fr` to get everything in French. Nothing leaves your computer.

### With your own maps

1. Export one map per element: same area, same size, no legend or scale bar.
2. Copy a template from [examples](examples) and fill in your file names: `raw_counts.json` for counts (CSV, 16-bit TIFF), `images.json` for pictures (PNG, TIFF, BMP).
3. Run it:

```bash
python edx.py my_field.json      # ratio maps, histograms, numbers
python audit.py my_field.json    # report
```

Choose raw counts whenever you can. A picture only gives a visual ratio, with no uncertainty, because display settings change its values.

## Polish your sample. Please.

**For results you can rely on, work on a flat section with a mirror polish.** No software will polish your sample for you, this one included.

## Good to know

- **It is a tool to interpret, not the final word.** The result depends on the threshold, the grouping and the field you chose. Check it against the original maps and what you know of the material.
- **A ratio of counts is not a concentration.** Absorption and overlapping peaks are not corrected. The app does not remove the background; the Python scripts do if you [give a background map](docs/settings.md).
- **Maps must be aligned.** The app only fits small size differences. The Python scripts warn you when maps look shifted, then you enter the shift.
- **Light elements are less accurate.** On the same glass, sodium came out 13 % too low.

## Going further

The calculations are covered by 27 tests, simulated maps and six open datasets: [methods and simulations](docs/methods.md), [tests on open data](docs/open_data.md), [settings](docs/settings.md), [guide](docs/guide.md).

## Credits

Example in the app: [raw EDS data of a Cr-Nb-Ti-Zr alloy](https://doi.org/10.5281/zenodo.15424511) by M. Knapek (2025), file `EDS_Fig9b.h5`, CC BY 4.0, published with [this article](https://doi.org/10.1016/j.mtcomm.2025.112951). Four element windows and the electron image were extracted, values unchanged. The authors have not reviewed our results.

Images made from open data: [EDS maps of sintered refractory alloys](https://doi.org/10.5281/zenodo.13834660) by J. Kozlík (2024), CC BY 4.0, published with [this article](https://doi.org/10.1007/s11661-024-07595-2). Cropped, coloured and divided by us. The authors have not reviewed them. Glass and mineral maps: [T. Lam (2026)](https://doi.org/10.5281/zenodo.21299375), CC BY 4.0. The other datasets are credited on the [open data page](docs/open_data.md).

The data belong to their authors and stay under the [Creative Commons Attribution 4.0 licence](https://creativecommons.org/licenses/by/4.0/), including the example inside the app and the figures made from them. The MIT licence covers the code only.

Code by Hugo Lefer, [MIT licence](LICENSE). To cite it: [CITATION.cff](CITATION.cff).
