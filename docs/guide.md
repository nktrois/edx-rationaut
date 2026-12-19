# Guide

*English · [Français](guide.fr.md)* · [Back to README](../README.md) · [Settings](settings.md) · [Methods](methods.md)

## Prepare the files

Put copies of your exports in a subfolder of the project. Git ignores them, so they will not be published. All maps must cover the same area with the same number of pixels.

- **Images** (`niveau` A): give the colour channel. The ratio stays visual, even with a 16-bit TIFF.
- **Raw counts** (`niveau` B): whole numbers per pixel, as CSV without a header or 16-bit grey TIFF. No normalised, filtered or corrected map. Whole numbers alone do not prove that these are counts: check your export.

## Run

```bash
python edx.py my_field.json
python audit.py my_field.json
```

`edx.py` writes the maps, histograms, values (NPZ) and a record of the settings. `audit.py` writes an HTML page that sums up the usable share of each map and the warnings. It also accepts several files, or a folder that only holds configurations. Figures, reports and tables are in English. Add `--lang fr` for French.

## Unlock the threshold test

Add this to your file, and set to `true` only what you have checked:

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

In order: raw counts, independent windows, comparable exposures, checked alignment, threshold chosen in advance. All five are needed, with a positive threshold, no subtracted background and no saturation. Passing the threshold does not prove the chemical nature of a spot. If you read the same field several times, give the total with `--readings`: two block sizes at three times count as six.

## Repeat the checks

```bash
python simulations/simulate.py
python simulations/sensitivity.py
python -m unittest tests.test_core tests.test_report tests.test_assumptions tests.test_language
python open_data/external.py --download
python open_data/gallery.py
```

The last two lines download about 82 MB from Zenodo, verify the file checksums and rebuild the figures. `bsdtar` is needed to open the 7z archives: on Windows 10 and later, it is the system `tar.exe`.
