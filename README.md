# A real-world LVDC dataset for event-driven monitoring and signal prioritization

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.18524234">
    <img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.18524234-blue?style=flat-square" alt="DOI">
  </a>
  <img src="https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey?style=flat-square" alt="License: CC BY 4.0">
  <img src="https://img.shields.io/badge/Data-Real--world%20LVDC-green?style=flat-square" alt="Real-world LVDC data">
</p>

<p align="center">
  <img src="figures/LVDC_conceptual_diagram_light.svg#gh-light-mode-only" width="500"
       alt="LVDC system schematic overview">
  <img src="figures/LVDC_conceptual_diagram_dark.svg#gh-dark-mode-only" width="500"
       alt="LVDC system schematic overview">
</p>

Real-world time-series measurements from operational low-voltage direct current (LVDC) installations with hybrid AC/DC infrastructure. Data were logged through industrial monitoring interfaces and capture voltage dynamics, small changes between consecutive samples, value granularity and timing irregularities under normal operating conditions.

> Curated as part of the [SHIFT2DC](https://www.shift2dc.eu) Horizon Europe project (Grant Agreement No. 101136131) and described in an accompanying Data Descriptor manuscript.

---

## Datasets

| ID | Installation | Battery | Date | Sampling | Duration |
|----|-------------|---------|------|----------|----------|
| **A** | 380 V hybrid AC/DC | Off | 2025-05-02 | ~1 s | 24 h |
| **B** | 380 V hybrid AC/DC | On | 2024-05-10 | ~1 s | 24 h |
| **C** | 700 V AFE | — | 2025-12-15 to 2025-12-17 | ~1 s | 33.6 h (with gaps) |

Datasets A and B were recorded at the same installation on different dates, with the battery off (A) and on (B). The power conditions also differ between the two recordings, so differences between A and B cannot be attributed to the battery alone. Dataset C is an independent complementary record from a second industrial partner at a higher voltage level.

Signal descriptions, units, and acquisition context for each dataset are provided in the `metadata/` directory.

---

## Repository structure

```
├── configs/
│   ├── datasets.yaml               # Dataset configuration (paths, identifiers)
│   └── matplotlibrc_figures_R2     # Typeface of the figures of the revised manuscript
├── data/
│   ├── raw/                        # Reference CSV datasets used in the manuscript
│   ├── processed/                  # Derived file of Dataset C (column order of the header)
│   └── original_from_partners/     # Original files as received, preserved for traceability
├── metadata/                       # Signal descriptions, units, and acquisition context
├── scripts/
│   ├── validation/                 # Reproducible validation pipeline (01–07)
│   ├── reporting/                  # Figure and table generation scripts
│   ├── examples/                   # Standalone example scripts
│   ├── preprocess/                 # Dataset C alignment script and independent check
│   ├── tools/                      # Figure files of the manuscript and comparison of two runs
│   └── common/                     # Shared utilities and I/O configuration
├── figures/                        # Figure files of the manuscript and draw.io sources of the schematics
│   └── logos/                      # Partner and project logos
├── release/                        # Created by package_zenodo_examples.sh: example ZIP for Zenodo (not tracked)
├── run_all.sh                      # Entry point for the full validation pipeline
├── requirements.txt                # Python dependencies
├── README_ZENODO.md                # Description file included in the Zenodo record
└── CITATION.cff                    # Citation metadata
```

Pipeline outputs are written locally to:

```
out/
├── <DATASET>/          # A and B by default (DATASETS variable of run_all.sh)
│   └── <RUN_ID>/
└── reporting/
    └── <RUN_ID>/
```

`run_all.sh` uses a single `RUN_ID` for all the stages of a run. By default it is the UTC date and time at the start of the run (`YYYY-MM-DD_HHMMZ`). A custom identifier can be given when the pipeline is started:

```bash
RUN_ID="2026-11-23_1200Z_my_check" bash run_all.sh
```

When a script is run on its own without `--run-id`, it creates its own identifier; the format depends on the script (most validation scripts use `YYYY-MM-DD_HHMMZ_<git_hash>`).

---

## Quick start

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Run the full validation pipeline:**
```bash
bash run_all.sh
```

**Run the event detection example:**
```bash
python3 -m scripts.examples.01_event_detection_dvdt \
    --dataset-id A \
    --percentile 99.9 \
    --window-s 60 \
    --plot
```

See `scripts/examples/README_examples.md` for additional usage details.

**Prepare the figure files of the Data Descriptor** (requires Liberation Sans, Debian/Ubuntu package `fonts-liberation`; see Figures and tables of the Data Descriptor):
```bash
python3 scripts/tools/prepare_manuscript_figures.py
```

---

## Figures and tables of the Data Descriptor

The six figure files of the revised Data Descriptor are kept in `figures/`, with the names used in the manuscript. These are the files uploaded with the manuscript.

| Data Descriptor | File in `figures/` | Source |
|-----------------|--------------------|--------|
| Figure 1 | `LVDC_conceptual_diagram.pdf` | Schematic exported from `figures/LVDC_conceptual_diagram.drawio` |
| Figure 2 | `variable_distribution_AB.pdf` | Reporting stage 04, Dataset A (Datasets A and B contain the same variables, so the chart is the same for both) |
| Figure 3 | `raw_signals_AB.pdf` | Reporting stages 04 and 05, with a white background |
| Figure 4 | `zenodo_record_structure.pdf` | Schematic of the structure of the Zenodo record, exported from `figures/zenodo_record_structure.drawio` |
| Figure 5 | `dvdt_distribution_ccdf_stacked.pdf` | Reporting stage 01 |
| Figure 6 | `event_window_A.pdf` | Example script `scripts/examples/01_event_detection_dvdt.py`, Dataset A |

The values of Tables 3 to 5 are produced by `run_all.sh`. The files under `out/` are generated when you run it and are not included in the repository; `<RUN_ID>` is the identifier of each run.

| Data Descriptor | File |
|-----------------|------|
| Table 3 | `out/reporting/<RUN_ID>/tables/events_table.tex` |
| Table 4 | `out/reporting/<RUN_ID>/validation_summary/validation_summary.csv` |
| Table 5 | `out/<DATASET>/<RUN_ID>/signal_changes/stats/signal_changes.csv` and `autocorrelation.csv` (Datasets A and B) |

Validation stage 04 (cross-signal consistency) also writes, for Datasets A and B, the Spearman correlation between the recorded DC bus voltage (`NRE DCbus U`) and other signals to `out/<DATASET>/<RUN_ID>/cross_signal/stats/cross_signal_summary.json` (and `.csv`):

- branch powers K1, K4 and K6: keys `spearman_vbus_power_NRE_K1_P1`, `spearman_vbus_power_NRE_K4_P1` and `spearman_vbus_power_NRE_K6_P1`;
- battery current and AC/DC infeed current: keys `spearman_vbus_level_BAT_I` and `spearman_vbus_level_Nachladung_I`, computed over the recorded levels for the signals listed in `vbus_level_spearman_cols` of `configs/datasets.yaml`. A constant signal gives an undefined coefficient, written as `null`; this is the case of `BAT I` in Dataset A, where the battery current is 0 A in every row.

The two current keys are not written at tag `zenodo-v4`. There, the same values are obtained by running stage 04 with a copy of `configs/datasets.yaml` in which `BAT I` and `Nachladung I` are added to `power_cols_candidates`; they then appear under `spearman_vbus_power_BAT_I` and `spearman_vbus_power_Nachladung_I`.

The README of tag `zenodo-v4` describes the figures of the first version of the manuscript, which had five figures (no Figure 4) and used the default Matplotlib typeface. The derived file of Dataset C is regenerated and checked with the two scripts in `scripts/preprocess/`, which are not run by `run_all.sh` (see Data integrity notes).

### Preparing the figure files

Following the Figures section of the Scientific Data submission guidelines, all figures use the same typeface and text size: Liberation Sans (Debian/Ubuntu package `fonts-liberation`), with all text at 9 pt at the width at which each figure is placed in the manuscript. Figure 1 is placed at 0.75 of the text width and Figures 2 to 6 at the full text width (451.28 pt). Axis titles, panel titles, panel letters and the headers of the schematics are in bold. The exponents of the logarithmic axis of Figure 5 keep the usual Matplotlib superscript size.

1. **Figures 1 and 4 (manual step).** The two `.drawio` files specify Liberation Sans, with font sizes set so that the exported text measures 9 pt at the placement width. Open `figures/LVDC_conceptual_diagram.drawio` and `figures/zenodo_record_structure.drawio` in draw.io and export each one as PDF (zoom 100%, border 0, crop to the diagram, white background) to `figures/LVDC_conceptual_diagram.pdf` and `figures/zenodo_record_structure.pdf`.

2. **Figures 2, 3, 5 and 6.** Run from the repository root:

   ```bash
   python3 scripts/tools/prepare_manuscript_figures.py
   ```

   The script:
   - checks that the plotting scripts, `scripts/common/`, `configs/datasets.yaml` and the CSV files of Datasets A and B are identical to tag `zenodo-v4`, and reads the plotting scripts from that tag;
   - runs them once with the settings of `run_all.sh` (reference run) and once with the settings of the manuscript: the typeface from `configs/matplotlibrc_figures_R2`, and the text size, the bold titles and the figure size set in memory. The axis limits, tick positions and plotted data of every panel are taken from the reference run and checked;
   - composes Figure 3 and sets its width to 451.28 pt. Stage 05 places parts (a) and (b) on a new page whose label strips are transparent, so the script adds a white vector background behind the whole page; the drawing and the selectable text are not changed;
   - collects the PDF files of Figures 1 and 4 from `figures/`;
   - measures every text item of the six files at the placement width: the text must be Liberation Sans at 9 pt, except the superscripts of the logarithmic axis of Figure 5, which are at 6.3 pt, and the titles must be in bold. Otherwise the script exits with status 1.

   The six files are written to `out/manuscript_figures/`; the outputs of the two runs go to `out/<DATASET>/manuscript_figures_9pt/`, `out/reporting/manuscript_figures_9pt/` and the same folders with the suffix `_reference`. No file of the repository is modified.

3. **Copy to `figures/`.** After checking the figures in the compiled manuscript, copy the four figures generated from the data:

   ```bash
   cp out/manuscript_figures/{variable_distribution_AB,raw_signals_AB,dvdt_distribution_ccdf_stacked,event_window_A}.pdf figures/
   ```

`run_all.sh` itself is not changed: it draws the same figures with its default text sizes and the default Matplotlib typeface, as the example package archived in Zenodo does for Figure 6.

`scripts/tools/compare_runs.py` compares, file by file, the outputs of two runs of `run_all.sh` under `out/<DATASET>/<RUN_ID>/` and `out/reporting/<RUN_ID>/`, except the figure files (PDF, SVG and PNG). It ignores the run identifier and the `created_utc` fields, and exits with status 0 only if all compared files are identical.

It was used to check that the typeface of `configs/matplotlibrc_figures_R2` does not change the non-figure outputs of `run_all.sh`. A run with that typeface:

```bash
MATPLOTLIBRC=configs/matplotlibrc_figures_R2 RUN_ID="R2_fonts" bash run_all.sh
```

was compared with the run used for the first version of the manuscript:

```bash
python3 scripts/tools/compare_runs.py --old "2026-11-29_zenodo-v4" --new "R2_fonts"
```

The 63 compared files are identical.

---

## Data integrity notes

| Dataset | Observation |
|---------|-------------|
| **A** | No duplicated timestamps. ~30.9% of consecutive DC bus voltage samples are identical. |
| **B** | 1,440 duplicated timestamps (1.67%): in every minute, second :53 is missing and second :54 appears twice, and the two rows of each pair are not identical. Temporal sequence remains monotonic. |
| **C** | The raw CSV contains 12 CONNECTION_RESTORED entries. In the data rows after the second one (file line 17), the values do not follow the column order of the header; the order is determined from the data, using the relation between power, voltage and current. `scripts/preprocess/01_fix_dataset_C_alignment.py` writes a derived file with the header order to `data/processed/`, and `scripts/preprocess/02_check_dataset_C_column_order.py` checks it independently. The raw file is not modified. Details are given in `metadata/Dataset_C_LVDC_700V_AFE_complementary.md`. |

The validation and reporting pipeline for Datasets A and B is run with `run_all.sh`. The preprocessing and independent checks for Dataset C are run separately using the commands in `metadata/Dataset_C_LVDC_700V_AFE_complementary.md`.

---

## Intended use

- Analysis of LVDC voltage dynamics and event characterisation at the monitoring timescale (1 s)
- Development and benchmarking of event detection methods based on voltage and derived signals (e.g. dV/dt)
- Testing data-driven models on real recordings with sampling irregularities and value granularity
- Comparison of recordings with the battery off and on, taking into account the different recording dates and power conditions

---

## Citation

If you use this dataset, please cite:

```
Arroyo-Valle, F. J., Drexler, K., Roger, S., & Saldana, J. (2026).
A real-world low-voltage direct current (LVDC) dataset for event-driven
monitoring and signal prioritization. Zenodo.
https://doi.org/10.5281/zenodo.18524234
```

The DOI above is the concept DOI of the Zenodo record, which resolves to its latest version. The revised Data Descriptor cites version 4 of the record: https://doi.org/10.5281/zenodo.24230014.

A `CITATION.cff` file is included for reference manager compatibility.

---

## License

Released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See `LICENSE` for details.

---

## Funding and partners

This work received funding from the European Union's Horizon Europe programme under grant agreement No. 101136131 (SHIFT2DC project).

<p align="left">
  <img src="figures/logos/logo_shift2dc.svg" height="34" alt="SHIFT2DC"
       style="margin-right:12px; vertical-align:middle;">
  <img src="figures/logos/logo_circe.svg" height="34" alt="CIRCE"
       style="margin-right:12px; vertical-align:middle;">
  <img src="figures/logos/logo_fraunhofer.svg#gh-light-mode-only" height="34" alt="Fraunhofer IISB"
       style="margin-right:12px; vertical-align:middle;">
  <img src="figures/logos/logo_fraunhofer_white.svg#gh-dark-mode-only" height="34" alt="Fraunhofer IISB"
       style="margin-right:12px; vertical-align:middle;">
  <img src="figures/logos/logo_UV.svg#gh-light-mode-only" height="34" alt="Universitat de València"
       style="vertical-align:middle;">
  <img src="figures/logos/logo_UV_white.svg#gh-dark-mode-only" height="34" alt="Universitat de València"
       style="vertical-align:middle;">
</p>