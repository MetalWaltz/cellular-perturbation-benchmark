# cellular-perturbation-benchmark
Reproducible Norman K562 combinatorial perturbation benchmark accompanying the review "Predicting cellular perturbation responses across single cells and spatial contexts".
# Norman K562 holdout reproducibility

Companion repository for *Predicting cellular perturbation responses across single cells and spatial contexts* by Ronghao Kou, Shuya Zhao and Yu Zhao (Institute of Radiation Medicine, Chinese Academy of Medical Sciences and Peking Union Medical College, Tianjin, China).

## Purpose and design

This case study evaluates how baselines and metric choice affect prediction of mean transcriptional responses to held-out double perturbations in the pooled Norman K562 CRISPR activation screen. The pinned scPerturb release contains 111,445 cells, 105 single perturbations and 131 double perturbations. See [data provenance and download](data/README.md).

Profiles use per-cell normalization to 10,000 counts and natural log1p before averaging by perturbation. All singles are in training. Each of five seeded partitions splits double identities into 79 training, 26 validation and 26 test pairs. Each split scores the 1,000 genes with highest training-delta variance. Validation MSE selects the ridge penalty.

| Predictor | Prediction |
|---|---|
| No-change | Zero delta from the control profile |
| Train-mean | Mean delta across training perturbations |
| Additive | Sum of the two measured single-perturbation deltas |
| Ridge | Regularized target main effects fitted on training profiles |

The four metrics are raw-expression Pearson, control-referenced delta Pearson, training-mean-centred delta Pearson and interaction-residual RMSE. Constant predicted profiles give undefined correlations in the relevant delta metrics.

## Repository layout

- `scripts/` contains both analysis scripts and the submission Figure 2 renderer.
- `data/` records the archived input, download and checksum.
- `results/` contains the frozen identities, gene panels, validation losses, per-pair metrics, summaries and data audit.
- `supplementary/` contains sensitivity tables and underlying benchmark outputs.
- `figures/` contains the benchmark vector plots, submission Figure 2 and its split-level data.

## Reproduce

The archived benchmark used Python 3.12.14, NumPy 2.3.5, h5py 3.16.0 and ReportLab 4.4.9. The submitted Figure 2 exports record Matplotlib 3.11.1 and the renderer requests Arial.

From the repository root, install dependencies and obtain the input using [data/README.md](data/README.md).

```sh
python -m pip install -r requirements.txt
python scripts/norman_benchmark.py data/NormanWeissman2019_filtered.h5ad reproduced/main_refresh --scale log1p_cp10k
python scripts/figure2_submission.py --source figures/Figure2_final_source_data.csv --output-dir reproduced/figure2
```

See [REPRODUCE.md](REPRODUCE.md) for the full sensitivity workflow and verification notes.

## Interpretation

The five overlapping partitions describe sensitivity to split selection within one pooled experiment across eight technical lanes. Independent cultures would be needed to estimate biological uncertainty. The design assumes measured constituent singles and a same-screen control reference. Ridge estimates regularized main effects. Its improvement over additivity does not establish recovery of pair-specific epistasis. Interaction-residual RMSE equals delta RMSE on the additive-eligible cohort. The post-outcome sensitivity strata are descriptive because observed additive RMSE contributes to both group assignment and the paired difference.

## Citation and contact

Cite the companion manuscript using [CITATION.cff](CITATION.cff), and cite the original screen and harmonized data release. Correspondence goes to Yu Zhao at zhaoyu@irm-cams.ac.cn. [Norman et al.](https://doi.org/10.1126/science.aax4438) · [Peidli et al.](https://doi.org/10.1038/s41592-023-02144-y)
