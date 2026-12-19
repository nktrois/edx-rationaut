# Tests on open data

*English · [Français](open_data.fr.md)* · [Back to README](../README.md)

## Origin and use

Six Zenodo archives from five teams. The two Manchester acquisitions come from the same team. The metadata give [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for all six. The source files are not redistributed, apart from the small extract used as the app example. Totals, ratios and split simulations are our own calculations, without approval from the authors.

1. J. Donoghue, A. Vamvakeros, R. Docherty and S. J. Cooper (2025), Battery Imaging Library: Laboratory 2D FIB EDX NMC811 electrode, [fast, raw data](https://doi.org/10.5281/zenodo.17167544) and [slow, raw data](https://doi.org/10.5281/zenodo.17167545). Acquired at the University of Manchester. The earlier fast version 17073544 holds the same file, with an identical MD5. The authors ask to cite the [Battery Imaging Library](https://www.batteryimaginglibrary.com) and the article by R. Docherty et al. (2026), [Battery imaging library: multi-length scale and multi-modal synchrotron and laboratory battery imaging data for all](https://doi.org/10.1039/D6DD00321D). The year of the published paper differs from the preprint mentioned in the records. The records state an academic and educational purpose and ask to discuss any commercial use with the authors.
2. Q. Zhang, S. Benito, S. Weber and M. Stricker (2025), [Raw kikuchi patterns and EDS elemental mapping data for multi-modal data-driven microstructure characterization](https://doi.org/10.5281/zenodo.17748462). Only the file **20min_element_map_valid.csv** was used: a pellet of iron ore (hematite) reduced for 20 minutes. No diffraction data enter this test.
3. J. Kozlík (2024), [experimental data for the article "Phase Composition of AlTiNbMoV, AlTiNbTaZr and AlTiNbMoCr Refractory Complex Concentrated Alloys"](https://doi.org/10.5281/zenodo.13834660), article by J. Kozlík et al. (2024), [Metallurgical and Materials Transactions A](https://doi.org/10.1007/s11661-024-07595-2). File used: **Fig10_EDS_AlTiNbMoCr_as-sintered.spd**.
4. T. Lam (2026), [data for "Open-Source Workflow for NMF to Discretized Standards-Based SEM-EDS Quantification"](https://doi.org/10.5281/zenodo.21299375), submitted manuscript according to the record. Maps used: SRM 621 glass, wollastonite, albite and orthoclase.
5. M. Knapek (2025), [experimental data on a Cr-Nb-Ti-Zr alloy made by laser directed energy deposition](https://doi.org/10.5281/zenodo.15424511), published with [this article](https://doi.org/10.1016/j.mtcomm.2025.112951). File used: **EDS_Fig9b.h5**. Four element windows and the electron image are included in the app ([example.js](../example.js)), values unchanged. Results are in the [README](../README.md).

## Glass of certified composition

![Ca/Si compared with the certificate, and spread between blocks](standard.png)

The glass is Standard Reference Material 621. Its [NIST certificate](https://tsapps.nist.gov/srmext/certificates/archives/621.pdf) gives 71.13 % SiO₂, 10.71 % CaO, 12.74 % Na₂O, 2.76 % Al₂O₃ and 2.01 % K₂O by weight, so 0.1613 Ca atoms per Si atom. The maps hold about 14 counts per pixel, all energies included. Only the 128 central rows of each map are used, 1,024 pixels wide.

**Is the uncertainty right?** The glass is homogeneous, so the blocks should only differ by counting noise. The table compares their real spread with the announced uncertainty, for Ca/Si with the background removed. The expected values are 1 and 95 %.

| Map | Block | Usable | Real / announced spread | Within 1.96 u |
|---|---|---:|---:|---:|
| Glass | 4 × 4 | 29.3 % | 0.683 | 97.5 % |
| Glass | 8 × 8 | 99.7 % | 1.006 | 94.4 % |
| Glass | 16 × 16 | 100 % | 1.022 | 93.9 % |
| Glass | 32 × 32 | 100 % | 0.969 | 94.5 % |
| Wollastonite | 4 × 4 | 100 % | 0.988 | 94.9 % |
| Wollastonite | 8 × 8 | 100 % | 0.979 | 94.9 % |

**Do not read a map that is mostly masked.** In the first row, only 29.3 % of the blocks pass. They are the ones that received more Ca by chance: their median ratio is 1.40 times the real one. Larger blocks solve the problem.

**Is the ratio right?** RatioNaut gives a ratio of counts. To get atoms, each ratio was divided by the one measured on a mineral, then multiplied by the ratio of its ideal formula. This conversion is done in the script, not by the main program.

| Ratio in the glass | Mineral | Certified | Background removed | Error | Error, background left in | Error range, other windows |
|---|---|---:|---:|---:|---:|---:|
| Ca/Si | wollastonite | 0.1613 | 0.1602 ± 0.0008 | −0.7 % | +10.2 % | −1.1 to +1.6 % |
| K/Si | orthoclase | 0.0360 | 0.0365 ± 0.0005 | +1.1 % | +48.7 % | −2.1 to +1.7 % |
| Al/Si | orthoclase | 0.0457 | 0.0470 ± 0.0006 | +2.8 % | +65.0 % | +1.5 to +11.9 % |
| Al/Si | albite | 0.0457 | 0.0417 ± 0.0005 | −8.9 % | +49.9 % | −9.8 to −0.5 % |
| Na/Si | albite | 0.3473 | 0.3008 ± 0.0015 | −13.4 % | −13.3 % | −14.0 to −13.3 % |

The ± is the counting uncertainty only. The last column repeats the calculation with 30 to 60 other choices of peak and background windows. Ca and K come out well. Al depends on the mineral and on the windows. Na is clearly too low, whatever the windows: absorption is not corrected, and the cause was not studied further. The minerals are natural, and their ideal formulas are an assumption: the record does not give their analyses. One glass does not validate the tool for every material.

## Sintered AlTiNbMoCr alloy

![Nb/Ti ratio in blocks of 1, 2 and 4 pixels](counts.png)

The map is 256 × 200 pixels, with 1,100 one-byte channels per pixel, 10 eV each. The peaks fall within one channel of the energies of Nb Lα (2.17 keV), Mo Lα (2.29 keV) and Ti Kα (4.51 keV). Counts are summed over 11 channels centred on each peak. The background is not removed, and the Nb window receives part of the neighbouring Mo peak: in the molybdenum grain, the true niobium signal is therefore even lower than the number shown.

| 9 × 9 pixel window | Nb | Ti | Mo | Nb/Ti |
|---|---:|---:|---:|---:|
| A, niobium grain | 44.3 | 0.6 | 18.6 | 75 |
| B, molybdenum grain | 5.6 | 0.9 | 40.3 | 6.4 |
| C, alloy around them | 7.6 | 7.2 | 14.1 | 1.1 |

Mean counts per pixel, windows chosen by eye. With the default limits, 0.3 % of single pixels pass, then 69.1 % in 2 × 2 blocks and 96.6 % in 4 × 4 blocks. The README animation is smoothed (σ = 1.2 pixels) and the ratio scale is logarithmic.

## What can be checked?

![O and Fe maps and their ratio, without smoothing](zenodo-ratio.png)

**Negative check on import.** The CSV holds 131,670 distinct coordinates on 495 × 266 positions, with 14 element variables. Sums range from 99.999960 to 100.000036. The values are normalised, and the file does not say whether they are weight or atomic percentages. The extracted O and Si grids are rejected as counts by reader B. The descriptive O/Fe and Si/Fe ratios calculated directly and through chain A agree within a relative tolerance of 10⁻¹². Their medians are 0.06119 and 0.00718. No Poisson model was applied to these values.

**Manchester colour maps.** In the supplied files, the blue channel represents Al, green Ni and red C. For Al/Ni, without filtering, 58,874 pixels out of 874,776 (6.73 %) have a non-zero denominator in the fast map, against 499,685 out of 870,620 (57.39 %) in the slow one. In both cases, the median of the defined ratios is zero. A displayed intensity of zero does not prove that Ni or Al is absent.

![Share of pixels where displayed Ni is non-zero, fast and slow acquisitions](zenodo-coverage.png)

**Assumption on the raw format.** File sizes are compatible with 1,024 planes, as unsigned bytes for Fast and little-endian unsigned 16-bit integers for Slow. Read row by row, one spectral plane after another. The same integrated peaks and consistent spatial structures appear. On 16 × 16 blocks, the correlations between the sums of channels 312–322 and the Al rendering reach 0.993 and 0.999, and those between 69–79 and C, 0.980 and 0.995. These correlations do not calibrate the energies. The records are not enough to certify the encoding, the live time, the vendor corrections or the independence of the counts. No chemical decision or significance map is produced on these cubes.

The decoded totals are 293,141 and 4,757,017, or 0.3351 and 5.4639 per pixel over all planes. The grids differ, and no pixel-to-pixel match or causal comparison of duration is assumed. Experimental bands are named by their central index, ±5 channels included, counted from zero. The centres 23, 74, 124, 191 and 317 were chosen after looking at the integrated spectra. The analysis is exploratory.

## Does local variation predict held-out events?

![Area kept and predictive gain of the local model by block size](zenodo-prediction.png)

In each block, the integers of each band are split at random by a binomial draw of probability 1/2. The first half selects the eligible blocks with the usual count and uncertainty limits. It is used to predict the share X/(X+Y) in the second half. The local model uses the proportion of each block, the uniform model uses the sums over all blocks kept. Both are evaluated on the same held-out events. For the predicted share p and the held-out sums a, b, the loss is −Σ[a ln p + b ln(1−p)] / Σ(a+b). The gain, in nats per event, is the uniform loss minus the local loss. A positive gain favours the local model. The JSON also gives the gain over a permutation of the local proportions.

| Acquisition | Bands | Block | Area kept for training | Mean gain | Splits with positive gain |
|---|---|---|---:|---:|---:|
| Fast | 124/191 | 32 × 32 | 59.98 % | −0.00519 | 0/32 |
| Slow | 124/191 | 8 × 8 | 56.59 % | −0.00324 | 0/32 |
| Slow | 124/191 | 16 × 16 | 72.84 % | +0.00859 | 32/32 |
| Slow | 124/191 | 32 × 32 | 89.58 % | +0.00931 | 32/32 |
| Fast | 317/191 | 32 × 32 | 6.73 % | +0.08632 | 32/32 |
| Slow | 317/191 | 32 × 32 | 88.96 % | +0.47671 | 32/32 |

**The outcome depends on the pair and the scale.** Even on Fast, the second pair beats the uniform model in a small part of the field. The first pair fails despite a larger coverage. A single quality label would be misleading.

The split measures internal repeatability, given a single acquisition. Under a Poisson process, random thinning produces two independent processes before conditioning on the total. The 32 splits reuse the same events and are not 32 experiments. No p-value is drawn from them. The bands were selected on the integrated data and the blocks kept change with size. The comparison stays descriptive. Relief, background or saturation artefacts can be repeatable. Neither chemical accuracy nor physical resolution is demonstrated.

## Reproduce

`python open_data/external.py --download`, then offline `python open_data/external.py`. SHA-256 checksums and sizes are pinned in [external.py](../open_data/external.py). No executable content is run. Named members are extracted in memory by bsdtar (on Windows, the system tar.exe). About 82 MB of downloads and 2.68 GB of sequential decompressed reading. Seed 20261218, 32 splits, blocks of 8, 16 and 32. The full mask before splitting is also checked on blocks of side 1, 4, 8, 16 and 32 with an independent formula. No threshold was tuned on the public archives.

The glass test is separate, because it downloads 1.25 GB: `python open_data/standards.py --download`.
