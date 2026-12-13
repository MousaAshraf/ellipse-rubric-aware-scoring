# Preregistration Deviations

## 1. Submission Snapshot

- Date: December 13, 2026
- Cutoff: 14:57 UTC (16:57 Cairo)
- Analysis status: Exploratory partial evaluation
- Run identifier: `866839e75dcdcb0d`

The original preregistration remains unchanged.

## 2. Planned vs. Completed Evaluation

| Component | Planned | Completed |
|---|---:|---:|
| Evaluation essays | 1,297 | 800 matched attempted |
| Batch checkpoints | 2,250 | 1,292 |
| Models | 2 | 2 evaluated |
| Prompt conditions | 3 | 3 evaluated |
| Generation seeds | 42, 43, 44 | 42 partially evaluated |
| Bootstrap replicates | 10,000 | 10,000 |
| Permutation replicates | 10,000 | 10,000 |
| Manual evidence audit outputs | 180 | 106 reviewed |

## 3. Evaluation Coverage

The preregistered evaluation could not be completed before the submission cutoff because of limited GPU availability, runtime interruptions, and computational time constraints.

A total of 800 essays were attempted across all six model-condition combinations. Of these, 635 essays had valid scores for each criterion across all six combinations.

The submission therefore reports exploratory partial results rather than a completed confirmatory evaluation.

## 4. Repeat-Run Stability

The planned repeat runs using seeds 43 and 44 on the frozen 100-essay subset were not completed.

Consequently, no conclusions regarding repeat-run stability or stochastic scoring consistency are claimed.

## 5. Manual Evidence Audit

The manual evidence audit was performed on an earlier inference snapshot.

- Planned outputs: 180
- Reviewed outputs: 106
- Distinct reviewed essays: 21
- Fully matched essays across all six combinations: 15

Although 134 audit outputs were available at the submission cutoff, the additional outputs were not incorporated into the completed manual review.

The audit remains descriptive and exploratory, with a single reviewer and AI assistance in interpreting the evaluation categories.

## 6. Human-to-Human Agreement

Direct analysis of individual human rater scores was not completed.

Published human reliability statistics from the ELLIPSE corpus paper are reported as contextual references, not directly comparable performance ceilings.

## 7. Preserved Experimental Controls

The following components were retained from the frozen experimental design:

- Evaluation split and essay identifiers.
- Model checkpoints and revisions.
- Three zero-shot prompting conditions.
- Fixed shuffled-rubric mapping.
- Generation parameters and batch configuration.
- Output schema and validation procedures.
- Primary and secondary evaluation metrics.
- Bootstrap and permutation procedures.
- Development-median baseline.

## 8. Interpretation

The observed results support the research hypothesis on the available partial sample. However, incomplete coverage and condition-dependent output validity limit generalizability.

The findings should not be interpreted as a completed preregistered confirmation or evidence of deployment-ready automated essay scoring.

## 9. Reproducibility

The aggregate results and snapshot manifests are preserved under `results/final_analysis/`.

The checkpointed inference pipeline can be resumed to complete the remaining planned experiments without changing the frozen experimental configuration.