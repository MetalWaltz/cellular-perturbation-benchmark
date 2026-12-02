# Reproduce the Norman K562 case study

Run from the repository root. Install the recorded Python dependencies and follow [the data instructions](data/README.md). The archived analysis ran under Python 3.12.14. Use a fresh output directory for each run.

```sh
python -m pip install -r requirements.txt
python scripts/norman_benchmark.py data/NormanWeissman2019_filtered.h5ad reproduced/main_refresh --scale log1p_cp10k
python scripts/norman_benchmark.py data/NormanWeissman2019_filtered.h5ad reproduced/coverage --scale log1p_cp10k --good-coverage-only
python scripts/norman_benchmark.py data/NormanWeissman2019_filtered.h5ad reproduced/control_expression --scale log1p_cp10k --gene-panel control-expression
python scripts/norman_sensitivity_summary.py reproduced/main_refresh reproduced
python scripts/figure2_submission.py --source figures/Figure2_final_source_data.csv --output-dir reproduced/figure2
```

Compare the primary CSVs against `results/` and the sensitivity outputs under `reproduced/main_refresh/norman_sensitivity/` against `supplementary/`. The benchmark regenerates deterministic splits from the fixed dataset and seeds. The archived manifest records the expected identities. The sensitivity summary checks identical assignments and exact equality of its primary inputs. Use the recomputed primary directory for that check. Floating-point formatting can vary across NumPy/BLAS versions. The sensitivity script generates the three S1/S2 CSVs and copies the underlying alternative-run outputs. The archived Word tables are formatted summaries of the CSVs.

The benchmark generates `norman_holdout.svg` and `norman_holdout.pdf` in each run directory. The separate Figure 2 renderer writes `Figure2_submission.svg`, `Figure2_submission.pdf` and `Figure2_submission_600dpi.png`. It reads the archived split-level CSV directly. Arial is needed to match the archived typography. Font availability, backend versions and export metadata can affect byte-level matches.

The deposited count matrix is normalized over all genes within each cell and transformed with natural log1p before averaging by perturbation. Raw Pearson refers to full profiles on that scale. `nan` marks undefined metrics in the analysis CSVs. The Figure 2 source records these as `NA`. Inspect the `defined` and `tested` counts in the split summary.

The coverage sensitivity retains 104,507 cells, including 11,183 controls. The control-expression sensitivity ranks genes by the control profile. Each run repeats penalty selection. S2 sorts each primary test fold by observed additive RMSE and assigns 13 pairs to each half.
