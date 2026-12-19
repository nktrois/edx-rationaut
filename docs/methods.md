# Methods and limits

*English · [Français](methods.fr.md)* · [Back to README](../README.md)

All numbers on this page come from simulations, repeated by the scripts in [simulations](../simulations). For real measurements, see the [tests on open data](open_data.md).

## 1. Scope and calculation

**A, exported image.** The ratio divides two colour or grey codes after identical processing. Automatic gain per element, a non-linear palette or clipping change the ratios. Only compare documented renderings. No Poisson uncertainty. Zeros of Y are grey.

**B, raw counts.** On each channel, a raw window P can be corrected with an independent background window F. For a known factor α, the net signal is S = P − αF and its estimated variance is P + α²F. Without a background, the continuum stays in the ratio. An additive background can create or weaken a contrast. Pixels that become negative after subtraction stay in the sums, without clipping. Block sums come before the filter. For normalised Gaussian weights w, the filtered variance is Σ wᵢ² Vᵢ, including at the edges. First-order propagation gives

**R = X/Y** and **u²(R) ≈ Vx/Y² + X² Vy/Y⁴**.

This assumes independent Poisson counts across pixels and windows, at comparable exposure. The covariance is missing if the windows overlap, if a background is shared, or if the maps were already filtered or deconvolved. The code rejects identical B files, but cannot certify that they are truly independent. The filter correlates neighbouring outputs. A number of pixels is not a number of independent trials.

**Mask B.** Keeps X and Y strictly positive, X²/Vx and Y²/Vy at least 10, and u/R at most 0.35. Without processing or background, effective counts are the counts themselves. Zeros have no usable relative uncertainty. The NPZ files keep the ratio before masking when defined, the masked ratio, the variances, the effective counts and the reasons, which add up (1 Y not positive, 2 X not positive in B, 4 and 8 too few counts, 16 too uncertain). A grey pixel remains unknown. The mask controls the estimated precision. It is not a significance test and does not correct for multiple comparisons. The detected fraction of the field includes masked pixels in the denominator, the fraction among valid pixels leaves them out. Neither corrects the selection bias.

## 2. Tests on simulated maps

Grid of 96 × 128. Ideal fractions of Fe, Cr, Si, O in the matrix (78, 18, 1.5, 2.5 %) and in three discs (50, 10, 15, 25 %). Radii of 4, 9 and 16 pixels. By construction, the response per unit fraction is the same. Expected counts are n × fraction × G / 0.78, with G = (0.65 + 0.70 x/127), multiplied by 0.54 below a sinusoidal boundary and by 1 elsewhere. Counts therefore vary across the map. The control matrix is more than 9 pixels away from the discs. These fractions are generator parameters, without chemical calibration. [Code](../simulations/simulate.py).

### Relief and shift

![Simulated signal variation for each relief model](simulated-relief.png)

On noise-free expected counts, the spatial coefficient of variation of O alone is **35.72 %**. For O/Fe it falls to **0 %** with the common factor, as algebra predicts. An extra transmission on O, linear from 0.45 to 1 with G, leaves **22.20 %** variation and a mean bias of **−32.16 %**. A horizontal shift of two pixels on the denominator alone leaves **6.39 %** variation, even without differential absorption. The first two columns are excluded from this check.

Confirmed with noise, σ = 1 filter and 40 runs per case. At 500 nominal Fe counts, the mean O/Fe bias in the valid matrix goes from +0.06 % to −32.35 % with differential absorption. More counts do not fix this bias. At 20 counts, even the common case reaches +29.73 %, with only 12.49 % of the matrix valid.

### Detection and size

![Same simulated field: raw ratio, after masking, after smoothing then masking](simulated-mask.png)

Seven nominal Fe levels (5, 10, 20, 50, 100, 200 and 500), 40 independent noise fields per level, fixed geometry, same draws for each treatment. A disc is found if at least half of its known footprint is valid and strictly exceeds 0.10 in Si/Fe or 0.18 in O/Fe. Blocks are projected back onto their footprint. This tests overlap at a known position, not a blind search.

**First tested Fe level, in counts/pixel,** where each size is found in at least 36 fields out of 40. The right column of each pair also requires a mean matrix coverage ≥ 90 %. These criteria only serve to compare the treatments.

| Treatment | Si, detection | Si, with coverage | O, detection | O, with coverage |
|---|---:|---:|---:|---:|
| Raw | 200 | not reached | 100 | not reached |
| Gaussian σ = 1 | 20 | 200 | 10 | 100 |
| Gaussian σ = 2 | 5 | 50 | 5 | 20 |
| 2 × 2 blocks | 50 | 500 | 50 | 200 |
| 4 × 4 blocks | 10 | 100 | 10 | 50 |

At 5 counts, σ = 2 finds every Si disc in 40/40 fields but keeps only **0.75 %** of the matrix. A 40/40 success gives an exact two-sided 95 % binomial lower bound of about 91.2 % for this geometry. Real shapes and contrasts are unknown.

To isolate the geometric effect, the equivalent diameter 2√(area/π) of Si is measured without noise, at the same threshold, against the pixelated disc. With σ = 2, the errors are **−1.03 %, +4.64 % and +3.21 %** by increasing radius. The 2 × 2 block enlarges the smallest diameter by 3.02 %. Results depend on block placement and threshold. No microscope spread function is simulated.

### False enrichment and uncertainty

Cross-check on 100 fields per condition, in matrix far from the interfaces. At 50 Fe counts, in raw Cr/Fe with a threshold of 0.45, false exceedances go from **3.03 % to 1.09 % of the whole matrix**. Only **32.17 %** of its pixels stay valid. Among them, **3.38 %** exceed the threshold. The mean of the field medians rises from 0.2271 to **0.2661**, for a true value of 0.2308. At 200 counts, it is 0.2300 after selection and coverage reaches 99.73 %. Selection can favour upward fluctuations of the numerator. Hence the before/after columns and the warnings.

For a uniform ratio of 0.2, with 5,000 independent 9 × 9 windows per level, σ = 1, before masking, at 50 Fe counts, the empirical standard deviation at the centre is 0.01966 against a mean u of 0.01951. At the corner, 0.03122 against 0.03129. At 5 counts, the symmetric interval R ± 1.96 u covers the true value in only 88.2 % of windows at the corner, undefined values counting as failures. The approximation is fragile at very low counts.

## 3. Experimental limits

- A high ratio can come from a local lack of Fe. Look at X and Y separately. Sensitivity, absorption, fluorescence and geometry vary between lines. The K lines of O and Si, less energetic than Fe K, can be absorbed more. A polished section reduces the geometric problem without making the ratio quantitative.
- Check the spectra for possible overlaps, notably Cr Kβ with Mn Kα and Si K with W M. The software does not separate lines. See [SEM Q&A, p. 34](https://www.stcloudstate.edu/cmia/_files/documents/sem-qa.pdf#page=34) and [MyScope, peak identification](https://myscope.training/EDS_X_ray_peak_identification).
- The typical order of magnitude of about 1 µm for X-ray mapping of bulk material [1] can cover many pixels. It depends on the acquisition conditions. The scale bar shows the image step. Smoothing adds no information below the interaction volume.
- Phase correlation has reported false shifts between perfectly aligned maps with different chemical contrasts. The shift stays manual and in whole pixels. No distortion correction. The internal bench covers simulated RGB PNG, grey mask, 16-bit TIFF and CSV. BMP, vendor palettes, real backgrounds and instrument acquisition remain to be checked. No native Oxford or Bruker reading: export a documented grid of counts.

## 4. Related tools

[ImageJ](https://imagej.net/ij/docs/menus/process.html) divides two images pixel by pixel, so does [HyperSpy](https://hyperspy.org/hyperspy-doc/current/user_guide/signal/generic_tools.html), and [eXSpy](https://exspy.readthedocs.io/en/latest/user_guide/eds.html) extracts intensities from spectra. The idea of a ratio is therefore not new. RatioNaut adds the separation between images and raw counts, an uncertainty carried through smoothing, and the share of the map lost to the mask. Correcting for relief [2] or getting compositions from spectra [3] needs other methods.

1. J. J. Friel and C. E. Lyman (2006). [X-ray mapping in electron-beam instruments](https://doi.org/10.1017/S1431927606060211). DOI 10.1017/S1431927606060211.
2. D. E. Newbury (2004, issue year). [Quantitative electron probe microanalysis of rough targets: Testing the peak-to-local background method](https://doi.org/10.1002/sca.4950260302). DOI 10.1002/sca.4950260302.
3. D. E. Newbury and N. W. M. Ritchie (2013). [Elemental mapping of microstructures by scanning electron microscopy-energy dispersive X-ray spectrometry (SEM-EDS): extraordinary advances with the silicon drift detector (SDD)](https://doi.org/10.1039/C3JA50026H). DOI 10.1039/C3JA50026H.

## 5. Controlling the risk per field

The mask and the test answer two different questions. The test uses **all** the separate blocks of the grid, before smoothing and without preselection on the observed ratio. For two independent Poisson sums X and Y, at the limiting ratio t of their expected values, X given X+Y=n is binomial with parameters n and t/(1+t). This follows directly from dividing the joint probability by the probability of the sum. See section 2 of K. Krishnamoorthy and J. Thomson (2004), [A more powerful test for comparing two Poisson means](https://doi.org/10.1016/S0378-3758(02)00408-1). The classical conditional test discussed in that article is used here.

Each tail is compared with α/(2M), where M = number of blocks × number of requested ratios × number of planned readings. By the union bound, the risk of at least one wrong directional decision per field is at most α under the model and for analyses specified in advance. Fields in a batch are treated separately. The correction is conservative. With a zero sum, no decision. The NPZ files store −1, 0, +1 and the smallest tail probability multiplied by 2M, capped at 1. It is not the probability that the hypothesis is true.

In the reference simulations at threshold 0.25 (expected values 25 and 100), 70 fields out of 2,000 have at least one wrong decision among 256 pixels. The observed frequency is 3.50 %, with an exact 95 % binomial interval of 2.74 to 4.40 %. A second, independent calculation checks the sensitivity to the assumptions. The parameters illustrate failure cases and represent no real instrument. Seed 637901 and 2,000 fields per scenario.

| Simulated scenario | Fields with at least one decision |
|---|---:|
| Independent Poisson at the boundary | 52/2000 (2.60 %) |
| Common factor, uniform between 0.25 and 1.75 | 62/2000 (3.10 %) |
| Each event recorded twice, expected value kept | 1,676/2000 (83.80 %) |
| Differential gamma gain, shape 10 and scale 0.1, on X | 1,998/2000 (99.90 %) |

Double counting breaks the Poisson law and causes statistical errors. In the last scenario, the ratio of observed expected values really changes with the local gain. The test detects this signal difference even with a constant composition ratio. It would be wrong to count these decisions as errors of the test on intensities. These scenarios explain the conditions to confirm in the JSON, the distinction between images and counts, and the absence of a chemical certainty score.
