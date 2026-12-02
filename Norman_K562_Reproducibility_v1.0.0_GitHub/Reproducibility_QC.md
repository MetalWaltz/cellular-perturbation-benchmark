# Reproducibility QC

## Manuscript and dataset

Reference: `V13.7_Predicting_cellular_perturbation_responses_with_figures.docx`, SHA-256 `155ceaa826381e3bd478b024430f4bdc1caab523cfbdce0d425a12b56f8534f7`. Checked Section 5, Table 4, Figure 2 and its caption, the sensitivity claims and companion S1–S2 Word tables, and Data and code availability.

Both local H5AD copies matched MD5 `c870e6967d91c017d9da827bab183cd6`. The primary audit and split counts reconcile 111,445 cells = 11,855 controls + 99,590 perturbed cells. The archived coverage run retains 104,507 cells, including 11,183 controls. A new download was not attempted after the direct endpoint probe failed to connect through the configured local proxy. The archived input was used for the full rerun.

## Primary design and numerical results

The frozen manifest has 1,180 rows. In each of seeds 1027, 2027, 3027, 4027 and 5027, it contains 105 singles in training and 79/26/26 doubles across train/validation/test. All 236 identities are unique within each split. Every double has both measured singles. Seeded permutations regenerated the listed fold identities. The test metric file has 520 rows for four models across 130 pair-by-split evaluations. Each split has 1,000 unique ranked genes. Source inspection confirms that primary feature selection uses only the training-delta variance. Ridge is fitted on training profiles and the five candidate penalties are ranked solely by validation MSE. Selected penalties in seed order are 0.1, 0.1, 1.0, 0.01 and 0.01, matching all test rows.

Recomputed mean and range across the five split means from pair-level CSVs. Values match Table 4 at its three-decimal precision.

| Model | Raw Pearson | Control delta Pearson | Centred delta Pearson | Residual RMSE | Paired RMSE / centred Pearson |
|---|---|---|---|---|---|
| No-change | 0.980 (0.976–0.983) | NA | −0.169 (−0.280 to −0.084) | 0.183 (0.168–0.197) | +0.096 (+0.088 to +0.111) / −0.984 (−1.111 to −0.889) |
| Train-mean | 0.988 (0.984–0.990) | 0.656 (0.627–0.693) | NA | 0.139 (0.129–0.144) | +0.051 (+0.046 to +0.059) / NA |
| Additive | 0.995 (0.993–0.996) | 0.913 (0.908–0.919) | 0.815 (0.806–0.830) | 0.088 (0.080–0.098) | 0 / 0 |
| Ridge | 0.997 (0.996–0.998) | 0.921 (0.910–0.931) | 0.843 (0.824–0.865) | 0.072 (0.065–0.074) | −0.016 (−0.026 to −0.011) / +0.028 (+0.009 to +0.056) |

The paired values use within-pair differences before averaging, then round at the end. Ridge improves RMSE in 100/130 and centred Pearson in 82/130 evaluations. All 130 no-change control-delta and 130 train-mean centred-delta values remain undefined in the archived and regenerated metrics. Their split summaries have zero defined scores.

## Sensitivity checks

| Setting or stratum | Ridge minus additive RMSE | Ridge minus additive centred Pearson |
|---|---|---|
| Main | −0.016 (−0.026 to −0.011) | +0.028 (+0.009 to +0.056) |
| High coverage only | −0.016 (−0.026 to −0.011) | +0.027 (+0.008 to +0.052) |
| Top control expression | −0.014 (−0.023 to −0.007) | +0.022 (+0.005 to +0.052) |
| Lower observed departure | −0.004 (−0.010 to −0.001) | +0.006 (−0.011 to +0.034) |
| Higher observed departure | −0.028 (−0.041 to −0.021) | +0.050 (+0.020 to +0.078) |

The S1/S2 summaries match the archived Word tables and Section 5. The control-expression no-change raw Pearson is 0.986 (0.985–0.988). The rerun sensitivity summary verified identical fold assignments across settings and reproduced the membership CSV, including both 13-pair halves in every split. Higher-departure ridge differences favour ridge on both metrics in all five splits. Lower-departure centred Pearson improves in three splits. These strata are post-outcome descriptions within a pooled screen.

## Figure 2 and version provenance

The image immediately before the V13.7 Figure 2 caption is `word/media/image3.png` (2048 × 1535). The desktop submission exports are byte-identical to the historical submission exports. Comparing candidate PNGs after resizing to the manuscript dimensions identified the submission layout, with mean absolute RGB-level difference of 1.14/255 versus 13.21 for the `Figure2_final` design and 15.19–19.86 for the two redesigned layouts. The 600 dpi source export is 4251 × 3188. The older layout files are excluded.

All 20 seed-by-model rows were matched to independent means from the per-pair CSV, covering 70 finite values and 10 undefined values. The archived SVG's 70 points and 14 mean bars were checked in plot coordinates. Two NA labels and both signed bracket values (+0.028 and −0.016) agree with the manuscript. Regeneration produced all three formats. The PNG is pixel-identical after RGB decoding. The SVG is identical after normalizing metadata and generated IDs. The PDF has identical extracted text and differs in bytes across rendering versions. The PDF was checked for text and page structure in this run.

## Executed rerun

This machine used Python 3.12.16, NumPy 2.5.5, h5py 3.16.0, ReportLab 4.4.9 and Matplotlib 3.11.2. The manuscript records Python 3.12.14 and NumPy 2.3.5. The archived submission exports record Matplotlib 3.11.1. An exact historical environment rerun was not performed.

The main benchmark, high-coverage analysis, control-expression analysis and S1/S2 summary all exited successfully in independent outputs. All 21 archived primary and sensitivity CSVs were compared with regenerated counterparts. All three split manifests and all three gene panels are byte-identical. The remaining CSVs preserve structure, membership and missingness, with maximum absolute numeric difference `7.55e-15`. Both benchmark vector plots were regenerated. The archived Word tables were checked against the reconstructed summaries and preserved as supplied.
