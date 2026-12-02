# Repository file inventory

The source contains 35 regular files and three subdirectories. No compressed archive files were present. The internal ZIP containers of the source DOCX and V13.7 were read as Office documents. Original files were read only. The table records repository disposition for each source entry.

| Original relative path | Bytes or type | Repository disposition |
|---|---:|---|
| `data_audit.json` | 7,241 | results/data_audit.json |
| `evidence_and_data_sources.md` | 10,521 | Excluded broader manuscript evidence notes |
| `Figure2_submission.pdf` | 75,276 | figures/Figure2_submission.pdf |
| `Figure2_submission.svg` | 44,730 | figures/Figure2_submission.svg |
| `Figure2_submission_600dpi.png` | 445,103 | figures/Figure2_submission_600dpi.png |
| `Figure2_submission_comparison.png` | 307,140 | Excluded historical comparison image |
| `norman_benchmark.py` | 14,256 | scripts/norman_benchmark.py |
| `norman_holdout.pdf` | 8,668 | figures/norman_holdout.pdf |
| `norman_holdout.svg` | 24,032 | figures/norman_holdout.svg |
| `norman_sensitivity/` | Directory | |
| `norman_sensitivity/control_expression/` | Directory | |
| `norman_sensitivity/control_expression/data_audit.json` | 7,241 | supplementary/control_expression/data_audit.json |
| `norman_sensitivity/control_expression/paired_vs_additive.csv` | 4,994 | supplementary/control_expression/paired_vs_additive.csv |
| `norman_sensitivity/control_expression/ridge_validation.csv` | 821 | supplementary/control_expression/ridge_validation.csv |
| `norman_sensitivity/control_expression/split_manifest.csv` | 37,068 | supplementary/control_expression/split_manifest.csv |
| `norman_sensitivity/control_expression/split_summary.csv` | 10,022 | supplementary/control_expression/split_summary.csv |
| `norman_sensitivity/control_expression/test_metrics.csv` | 53,846 | supplementary/control_expression/test_metrics.csv |
| `norman_sensitivity/control_expression/training_genes.csv` | 81,076 | supplementary/control_expression/training_genes.csv |
| `norman_sensitivity/coverage/` | Directory | |
| `norman_sensitivity/coverage/data_audit.json` | 7,237 | supplementary/coverage/data_audit.json |
| `norman_sensitivity/coverage/paired_vs_additive.csv` | 4,979 | supplementary/coverage/paired_vs_additive.csv |
| `norman_sensitivity/coverage/ridge_validation.csv` | 819 | supplementary/coverage/ridge_validation.csv |
| `norman_sensitivity/coverage/split_manifest.csv` | 37,048 | supplementary/coverage/split_manifest.csv |
| `norman_sensitivity/coverage/split_summary.csv` | 10,029 | supplementary/coverage/split_summary.csv |
| `norman_sensitivity/coverage/test_metrics.csv` | 53,828 | supplementary/coverage/test_metrics.csv |
| `norman_sensitivity/coverage/training_genes.csv` | 80,649 | supplementary/coverage/training_genes.csv |
| `norman_sensitivity/S1_settings_by_split.csv` | 1,373 | supplementary/S1_settings_by_split.csv |
| `norman_sensitivity/S2_strata_by_split.csv` | 841 | supplementary/S2_strata_by_split.csv |
| `norman_sensitivity/S2_stratum_membership.csv` | 10,900 | supplementary/S2_stratum_membership.csv |
| `norman_sensitivity_summary.py` | 3,023 | scripts/norman_sensitivity_summary.py |
| `Norman_Supplementary_Tables_S1_S2.docx` | 37,296 | supplementary/Norman_Supplementary_Tables_S1_S2.docx |
| `paired_vs_additive.csv` | 4,982 | results/paired_vs_additive.csv |
| `REPRODUCE.md` | 3,571 | REPRODUCE.md (adapted) |
| `ridge_validation.csv` | 821 | results/ridge_validation.csv |
| `split_manifest.csv` | 37,068 | results/split_manifest.csv |
| `split_summary.csv` | 10,024 | results/split_summary.csv |
| `test_metrics.csv` | 53,850 | results/test_metrics.csv |
| `training_genes.csv` | 80,665 | results/training_genes.csv |

## Recovered and newly written files

- Recovered `scripts/figure2_submission.py` and `figures/Figure2_final_source_data.csv` from the historical Figure 2 workspace. The plot script copy redirects its default input into `figures/` and writes output to `reproduced/figure2/` by default. Model scripts remain byte-identical.
- Adapted `REPRODUCE.md` to the new tree and documented isolated output paths.
- Added `README.md`, `data/README.md`, `requirements.txt`, `CITATION.cff`, `.gitignore`, the four reports and the checksum manifest.
- The provenance JSON files, sensitivity run CSVs, figures and archived supplementary Word file are unchanged copies. The data files and manuscript used for QC remain outside the candidate.

## Repository tree

```text
.gitignore
CITATION.cff
GitHub_Upload_Checklist.md
Missing_Files_Report.md
README.md
REPRODUCE.md
Repository_File_Inventory.md
Reproducibility_QC.md
SHA256SUMS.txt
data/
data/README.md
figures/
figures/Figure2_final_source_data.csv
figures/Figure2_submission.pdf
figures/Figure2_submission.svg
figures/Figure2_submission_600dpi.png
figures/norman_holdout.pdf
figures/norman_holdout.svg
requirements.txt
results/
results/data_audit.json
results/paired_vs_additive.csv
results/ridge_validation.csv
results/split_manifest.csv
results/split_summary.csv
results/test_metrics.csv
results/training_genes.csv
scripts/
scripts/figure2_submission.py
scripts/norman_benchmark.py
scripts/norman_sensitivity_summary.py
supplementary/
supplementary/Norman_Supplementary_Tables_S1_S2.docx
supplementary/S1_settings_by_split.csv
supplementary/S2_strata_by_split.csv
supplementary/S2_stratum_membership.csv
supplementary/control_expression/
supplementary/control_expression/data_audit.json
supplementary/control_expression/paired_vs_additive.csv
supplementary/control_expression/ridge_validation.csv
supplementary/control_expression/split_manifest.csv
supplementary/control_expression/split_summary.csv
supplementary/control_expression/test_metrics.csv
supplementary/control_expression/training_genes.csv
supplementary/coverage/
supplementary/coverage/data_audit.json
supplementary/coverage/paired_vs_additive.csv
supplementary/coverage/ridge_validation.csv
supplementary/coverage/split_manifest.csv
supplementary/coverage/split_summary.csv
supplementary/coverage/test_metrics.csv
supplementary/coverage/training_genes.csv
```
