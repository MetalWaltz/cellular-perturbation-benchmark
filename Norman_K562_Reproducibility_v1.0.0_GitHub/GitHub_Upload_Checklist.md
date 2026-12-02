# GitHub upload checklist

- [x] Match the release candidate to V13.7 Section 5, Table 4, Figure 2 and S1–S2.
- [x] Verify the archived data checksum, split and gene integrity, validation choices and undefined scores.
- [x] Rerun the three benchmark settings, sensitivity summary and submission Figure 2 in isolated outputs.
- [x] Include author and citation metadata, script dependencies and the pinned data acquisition instructions.
- [x] Exclude H5AD files, manuscript and review history, conversation records, virtual environments, caches, temporary files and historical figure drafts.
- [x] Inspect public candidate text and script paths for common credential signatures and hard-coded Windows paths. Check included Office and PDF metadata. The manuscript's corresponding-author institutional email is retained.
- [x] Verify release contents against `SHA256SUMS.txt`.
- [ ] Obtain author and institution approval for public release and the licensing decision. The source contained no repository license.
- [ ] Upload the approved files using the intended repository and release metadata. This delivery performs local packaging only.
