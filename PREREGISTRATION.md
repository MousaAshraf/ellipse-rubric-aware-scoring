# Research Pre-registration

**Project:** Rubric-Aware Prompting for Criterion-Level Essay Scoring  
**Challenge:** CIS-AI-MER-01 — Center for Informatics Science, Nile University  
**Date:** 8 December 2026  
**Version:** 1.0 (initial protocol)  
**Status:** Planned; all hypotheses and analyses below are prospective, not results.

## 1. Research question and motivation

**Does rubric-aware prompting improve criterion-level essay scoring?**

This study investigates whether giving an instruction-tuned large language model (LLM) the correct scoring rubric improves agreement with expert human ratings, compared with providing criterion names alone or providing a deliberately incorrect (shuffled) rubric.

The ELLIPSE corpus provides six analytic proficiency scores from trained raters. Although LLMs can assess writing without explicit scoring descriptors, it is unclear whether meaningful rubric information improves agreement for these particular criteria, rather than simply adding more instructions. The shuffled-rubric control is intended to distinguish the effect of correctly aligned descriptors from the effect of rubric presence alone.

Two similarly sized models from different model families will be evaluated to examine whether the rubric effect is consistent across models. The study is not designed to establish a causal effect of model architecture, since the models also differ in training, tokenization and instruction tuning.

## 2. Hypotheses and decision rules

Let QWK(c, m, p) denote quadratic weighted kappa between model predictions and human reference scores for criterion c, model m and prompting condition p. Let macro-QWK be the unweighted mean of QWK across the six criteria.

### Primary hypothesis (H1)

For each of the two models, the full-rubric condition is expected to have higher macro-QWK than the criterion-names-only condition:

- H0: The full rubric does not improve macro-QWK relative to names only.
- H1: The full rubric improves macro-QWK relative to names only.
- Effect size: delta_QWK = macro-QWK(full) − macro-QWK(names only).
- Expected direction: delta_QWK > 0.

The two model-specific primary comparisons will use two-sided paired permutation tests with Holm correction across the two tests (family-wise alpha = 0.05). Direction will be determined from the observed effect, not from the p-value alone.

The cross-model hypothesis is supported if both models have positive effects and both adjusted p-values are below 0.05. If only one model meets these conditions, the result will be described as model-dependent or partial support, not as general support. A statistically significant negative effect is evidence against the directional hypothesis for that model; negative effects without significance or confidence intervals including zero do not establish improvement. Non-significant positive effects are inconclusive, not evidence of equivalence.

### Secondary hypotheses (H2 and H3)

- H2: Full-rubric prompting will yield higher macro-QWK than shuffled-rubric prompting.
- H3: Criterion-names-only prompting will yield higher macro-QWK than shuffled-rubric prompting, because misleading descriptors may harm scoring.

The expected overall ordering is full rubric > names only > shuffled rubric. This ordering is a secondary expectation; failure of H3 does not automatically invalidate H1. Lower mean absolute error (MAE) under the full rubric is an additional expected outcome.

## 3. Dataset and held-out evaluation

**Dataset:** English Language Learner Insight, Proficiency and Skills Evaluation (ELLIPSE) corpus (Crossley et al., 2023).

**Source:** https://github.com/scrosseye/ELLIPSE-Corpus

The study will use the final corpus of reliably scored essays, not the larger raw corpus containing excluded essays, for model evaluation. The six target criteria are cohesion, syntax, vocabulary, phraseology, grammar and conventions. The reference is the published aggregate human score for each criterion. The holistic score and demographic information will not be given to the models or used as predictors.

### Split and eligibility

1. Download the official training and test files and record their revision, paths, checksums and row counts.
2. Retain unique essays with nonempty text and finite human scores on the published 1.0–5.0 scale for all six criteria. Log exclusions and avoid duplicate text/IDs across partitions. Use the official essay ID for joins.
3. Preserve the official training/test partition. From the eligible official test partition, select a fixed held-out evaluation sample of ceil(0.20 × N) essays, where N is the total number of eligible unique essays across both partitions, by uniform sampling without replacement with seed 42 (after sorting by essay ID). If N = 6,482, the target is 1,297 essays. The remaining official test essays will stay unused; none will be moved into development.
4. If the eligible official test partition contains fewer than the target, reserve the entire official test set and supplement the held-out sample from the eligible training partition using the same deterministic sampling rule; keep these essays out of development and baseline fitting. Document this contingency before inference.
5. Use only the remaining official training data for computing the naive baseline and for engineering/development checks. Do not use the held-out ratings for prompt design, model choice, decoding choices or tuning.
6. Commit a split manifest containing essay IDs, counts and seed before running any scoring experiment. Use exactly the same evaluation essays in all three conditions for both models.

No training, fine-tuning, retrieval of labelled examples or in-context demonstrations will be performed. The test labels are used only for reference-based analysis after inference.

## 4. Models and computing environment

| Model | Exact Hugging Face checkpoint ID | Intended precision |
|---|---|---|
| Qwen3-8B | `Qwen/Qwen3-8B` | BF16, no weight quantization |
| Llama 3.1 8B Instruct | `meta-llama/Llama-3.1-8B-Instruct` | BF16, no weight quantization |

Both are approximately 8-billion-parameter decoder-only instruction-following models. The similar parameter counts reduce large differences in scale, while using different model families provides a limited check of robustness across models.

- Environment: Google Colab, NVIDIA L4 GPU (reported available VRAM: 22.03 GiB; BF16 supported).
- Inference only: evaluation mode, no gradients, BF16 model weights and computation; one model resident on the GPU at a time. No 4-bit or 8-bit weight quantization, adapters or fine-tuning.
- Qwen3: explicitly disable thinking mode via its official chat template (`enable_thinking=False`). Use the official instruction chat template for Llama 3.1.
- Resolve and record immutable model/tokenizer revision hashes before inference; pin library versions and record CUDA, driver, GPU and software configuration in the repository. Do not silently accept a changed checkpoint.
- Llama access requires accepting its applicable model license/access terms. Access and actual BF16 runtime feasibility must be verified before evaluation.
- If the planned hardware/model combination is unavailable, or BF16 cannot fit even with batch size one, document the issue and commit a dated amendment before scoring held-out essays with a changed configuration. Do not quietly mix precision modes or checkpoints within a comparison.

## 5. Experimental design

The manipulation is rubric information in the prompt. The three conditions will be repeated within each model, resulting in six model-condition combinations.

| Condition | Rubric content |
|---|---|
| Full rubric (F) | Original ELLIPSE analytic criterion names, definitions and correctly aligned score-level descriptions for levels 1–5. |
| Criterion names only (N) | The same six criterion names and allowed score scale, without criterion definitions or score-level descriptions. |
| Shuffled rubric (S) | The same definitions and the same score-level description texts as F, but the score-level descriptions are assigned to incorrect numeric levels within each criterion. |

### Shuffled-rubric operational definition

The original rubric will be stored as structured JSON with a definition and a mapping from numeric levels 1–5 to descriptors for each criterion. For each criterion, permute its five descriptors using a deterministic random generator initialized with seed 42 and reject any permutation with an unchanged descriptor position (a derangement). Process criteria in the fixed order listed in Section 3. Save the actual mapping and shuffled JSON in version control.

Criterion names, definitions, numeric score labels, display order and formatting remain unchanged; only the association between score levels and descriptors changes. Exactly the same corrupted rubric is used for all essays, runs and both models. Shuffling is not merely reordering intact rubric rows.

This operational definition is a prospective assumption pending the challenge organizer's clarification. If the requested definition differs, a dated amendment will be committed before the first scoring experiment. No alternative shuffle will be selected on the basis of results. The original rubric transcription and exact prompt text will be verified and committed before evaluation.

### Controlled variables

| Factor | Control |
|---|---|
| Prompting strategy | Zero-shot in every condition; no examples or condition-specific persona. |
| Task instructions | Identical scoring instructions and required output structure. |
| Data | Identical essay IDs, text and reference scores. |
| Criteria | Same six criteria and order. |
| Evaluation | Same score scale, parser, metrics and statistical analysis. |
| Inference | Same checkpoint, precision, decoding settings and batch configuration within each model. |
| Scoring format | One independent model call per essay, producing all six scores, confidence values and evidence-based justifications. |
| Context | Each call starts fresh; no prior essay or condition output in the conversation. |

The full and shuffled rubric blocks contain the same descriptor text; names-only prompts are necessarily shorter. Input-token counts will be reported, and the difference in prompt length will be acknowledged as a limitation. Native model chat formatting is necessarily model-specific.

## 6. Scorer and inference protocol

All conditions use a shared prompt with a single variable rubric block. The essay is delimited and treated as data, not as instructions. The model must evaluate the complete essay independently against the requested criteria and return one valid JSON object.

For each of the six criteria, the required fields are:

- `score`: one of 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5 or 5.0.
- `confidence`: a numeric self-reported confidence from 0 to 1.
- `evidence`: one short, exact, contiguous quotation from the essay.
- `justification`: a concise explanation of how the quoted evidence supports the criterion score (one short sentence).

Intermediate half-point scores indicate performance between adjacent rubric levels. Confidence is a self-report, not a calibrated probability. Evidence and justifications will be required in **every** condition, so they are not another experimental variable. The model will not see human ratings.

### Generation settings and repetitions

- Decoding: stochastic sampling, temperature 0.7, top-p 0.8, top-k 20, no additional repetition penalty (1.0), maximum 768 new tokens; use the model's documented end-of-turn tokens.
- Use seed 42 for the main run; repeat with seeds 43 and 44 on a prespecified uniform subset of 100 held-out essays sampled with seed 123 (or all held-out essays if fewer than 100). The same subset is used for both models and all conditions.
- Primary inferential analyses use only the main run. Repeat runs quantify stability; the most favorable seed will not be selected and repeat observations will not be treated as independent essays.
- Before any held-out scoring, use synthetic essays and/or development essays only for technical validation (JSON format, memory and throughput), not to select prompts or decoding settings based on human-score agreement. Test batch sizes 4, 2, then 1 on a sufficiently long synthetic input; choose the largest that fits both models and all conditions with the output budget, then freeze it before evaluation.
- Process essays in a fixed, recorded order per run and use identical batch construction by essay ID in all conditions. Save raw completions, parsed outputs, timing, errors, seed and condition metadata incrementally to allow checkpointed resumption.
- No silent input truncation. Use the complete essay and rubric; if the configured context or hardware cannot accommodate an essay, record it as a technical failure under the applicable condition.

With 1,297 held-out essays and 100 repeated essays, the planned number of calls is 2 × 3 × (1,297 + 2 × 100) = 8,982, excluding technical checks and any recovery from infrastructure failure. Each call produces six criterion scores. Throughput will be estimated during the technical check; actual runtime is not assumed.

### Output validation and missingness

Extract a JSON object deterministically (allow removal of an enclosing Markdown code fence). Do not use another LLM, score clipping, rounding of invalid model scores or human judgement to repair predictions. Reject absent, nonnumeric, nonfinite or off-scale score fields. A missing criterion score is a failure for that criterion; retain other valid criterion scores. Store the raw model output.

Validate evidence by exact substring match against the essay and validate confidence separately. Missing or incorrect evidence, justification or confidence will be flagged but will not invalidate an otherwise valid score. This prevents evidence quality from selectively changing the scoring sample.

Do not retry invalid model answers. Retry only failed infrastructure requests with identical settings and recorded seeds; avoid duplicate observations. Report failure and valid-score coverage by model, condition and criterion. Main paired metrics use essays with valid scores for the relevant criterion in all six model-condition combinations, ensuring comparisons are made on common essays. Also report each condition's available-case metrics as sensitivity results. As an additional sensitivity analysis, retain all valid predictions and replace invalid predictions with the development-set median baseline for the missing criterion and report performance on all held-out essays; do not present imputed values as model outputs. If coverage is poor or substantially different between conditions, interpret complete-case conclusions cautiously.

## 7. Non-LLM baseline and human reliability

### Naive baseline

For each criterion, predict the median human score of the eligible development partition for every held-out essay. If the median falls between two allowed half-point scores, round to the nearest permitted score, resolving ties toward the lower value. Compute the baseline once without inspecting held-out ratings. Evaluate using the same QWK, MAE and confidence-interval procedures and common evaluation sample as the LLMs.

### Human agreement reference

Human-to-human agreement provides a reference for the uncertainty inherent in human scoring, not a strict mathematical upper bound on agreement with aggregate labels. Use the ELLIPSE paper's reported inter-rater reliability and state its metric, sample and adjudication status. Where the published individual-rater data can be unambiguously linked to held-out essays, compute criterion-level QWK and MAE between the first two independent pre-adjudication human ratings on the overlapping sample, with essay-level bootstrap intervals. Report the overlap and compare model results on that same subset as a descriptive sensitivity analysis.

If comparable individual ratings cannot be recovered, report the published reliability values separately with the explicit limitation that an ordinary Cohen's kappa and agreement on a different sample are not directly comparable to QWK against aggregate human scores. Do not imply that a model exceeding the published value has surpassed human raters.

## 8. Evaluation metrics

### Primary: macro quadratic weighted kappa (QWK)

Compute QWK for each criterion between the predicted and reference score, using the fixed nine ordered categories from 1.0 to 5.0 in 0.5 increments. Map scores to integers 0–8 via 2 × (score − 1) and use quadratic weights with the full fixed label set.

Macro-QWK is the arithmetic mean of the six criterion-level QWK values, weighting every criterion equally. Higher is better; 1 denotes perfect agreement, 0 chance-level agreement, and negative values indicate worse-than-chance agreement. If QWK is undefined because expected weighted disagreement is zero, report NA rather than assigning an arbitrary value; report resampling failures and do not claim a six-criterion macro-QWK if a required criterion is undefined.

### Secondary: mean absolute error (MAE)

For each criterion, compute the mean absolute difference between the predicted and aggregate human score on the original 1.0–5.0 scale. Lower is better. Report per-criterion MAE and the unweighted macro-MAE across the six criteria.

Other descriptive outcomes: mean signed error (prediction minus reference), exact and within-0.5-point agreement, score distributions, coverage, evidence validity and repeat-run stability.

## 9. Statistical analysis

The unit of resampling and permutation is the essay, not an individual criterion score. Scores for the same essay are dependent across conditions, criteria and models. Preserve this dependence by keeping the essay's full score vector together.

### Primary significance test: paired permutation test

For each model, compare F vs N using the signed difference in macro-QWK as the test statistic. Under the null of exchangeability of the two condition prediction vectors within essays, independently swap the two vectors with probability 0.5, leaving human ratings fixed, and recompute both macro-QWK values and their difference. For missing criterion scores, hold the prespecified common analysis masks fixed.

Use 10,000 random permutations, seed 2026, and the two-sided Monte Carlo p-value (1 + number of permuted absolute differences at least as large as the observed absolute difference) / (10,000 + 1). If a permutation statistic is undefined, report its count and do not make a confirmatory claim for that contrast unless all planned permutation statistics are defined. Correct the two primary model-specific p-values using Holm's procedure. Report observed differences, raw and adjusted p-values and confidence intervals. This test assumes within-essay exchangeability under the null; discuss this limitation when interpreting significance.

### Confidence intervals: paired bootstrap

Use 10,000 bootstrap resamples of held-out essay IDs with replacement, seed 2027. Resample the same essay IDs jointly for human ratings, models, conditions and all six criteria; apply the fixed validity masks within each resample. Recompute metrics and differences in each replicate. Report 95% percentile intervals (2.5th and 97.5th percentiles) for:

- QWK and MAE of each model-condition and the naive baseline, by criterion and in macro-average.
- Paired differences in macro-QWK and macro-MAE between conditions, and between model conditions and the baseline.
- Human agreement, where comparable individual ratings are available.

Report undefined bootstrap replicates; compute percentile intervals from finite replicates and disclose their number. If fewer than 95% of the planned replicates are finite for an estimate, flag its interval as unreliable. Point estimates and differences will be reported in their original metric units. Intervals are marginal, not simultaneous confidence intervals.

### Secondary and exploratory analyses

- Apply the same paired permutation procedure to F vs S and N vs S for both models. Use Holm correction across these four secondary QWK comparisons, separately from the primary family.
- For MAE, use the same paired permutation framework for all three pairwise contrasts in each model, with Holm correction across the six secondary macro-MAE tests. Define improvement as MAE(comparator) − MAE(target), so positive values favor the target.
- For cross-model robustness, compute [macro-QWK(F) − macro-QWK(N)] for each model and the difference between these two effects using a paired essay bootstrap. This is exploratory and must not be interpreted as isolating architecture.
- Criterion-level condition differences and baseline comparisons receive descriptive paired effect sizes and bootstrap intervals; no additional confirmatory significance claims will be made from these analyses.
- Repeats: report pairwise run-to-run QWK and mean absolute score change by criterion and condition, and variability of macro-QWK across the three runs on the fixed repeat subset. Report repeat-run coverage.

## 10. Error and evidence analysis

After the primary analysis:

1. Compare errors across the six criteria, reference score levels and model-condition combinations. Report score counts and avoid strong claims for sparsely represented levels.
2. Inspect confusion matrices, score distributions, signed bias, central-score bias and over/under-scoring at score extremes.
3. Compare absolute errors by essay-length quartiles (quartile cutoffs derived from development data).
4. Automatically measure exact quotation support (verbatim substring rate) and report invalid JSON, evidence and confidence rates separately.
5. Manually inspect a fixed sample of 30 held-out essays selected using seed 314 and shared across all six combinations. For each essay-condition-model output, review one randomly selected criterion, using the same criterion for that essay across all combinations. Hide model/condition labels where feasible and classify the quote as absent/non-verbatim, verbatim but irrelevant, relevant but insufficient, or relevant and reasonably supportive of the score. Report category proportions and acknowledge that this is a single-reviewer qualitative audit, not independent human scoring.
6. Illustrate failures with deterministic examples: the largest absolute errors and largest differences between full and names-only scores, with ties broken by essay ID and criterion order. Clearly distinguish such selected case studies from the random audit.
7. Explore whether confidence corresponds to absolute error; do not use confidence to exclude predictions or claim calibrated probabilities without calibration evidence.

## 11. Threats to validity and limitations

- **Pretraining contamination:** ELLIPSE and related public benchmark data may have appeared in model training. A held-out split prevents local tuning leakage, not pretraining exposure.
- **Rubric control:** A shuffled rubric tests sensitivity to incorrect score-level semantics; it does not isolate prompt length from semantic information in the names-only comparison.
- **Prompt sensitivity:** The results apply to this fixed zero-shot template and generation configuration, not all prompting techniques.
- **Model differences:** Two checkpoints do not constitute a representative model sample. Training, alignment, tokenizer and chat templates are confounded with architecture.
- **Human ratings:** Aggregated scores have uncertainty; agreement does not establish objective scoring validity. Human-to-human and model-to-aggregate comparisons may differ in difficulty.
- **Selection and dependence:** A fixed random held-out sample may be affected by rare score levels and shared writing prompts. Essay-level resampling assumes independent essays; document any identifiable clustering, repeated writers or shared prompts as limitations.
- **Output errors:** Invalid or missing predictions can introduce selection bias. Coverage and sensitivity analyses will be reported alongside common-case results.
- **Compute and repeatability:** Colab allocations and stochastic GPU operations can vary; seeded repeats and logged environments improve reproducibility but may not guarantee bitwise identity.
- **External validity:** Findings concern English learner essays and the ELLIPSE criteria; they should not be generalized to arbitrary educational settings or used for high-stakes grading without further validation.

## 12. Reproducibility, ethics and deviations

The repository will contain this initial pre-registration, versioned rubric JSON, saved shuffle mapping, split manifest, shared prompt template, experiment configurations, model revision hashes, dependency lock file, scoring and evaluation scripts, and an interactive or command-line demo that scores a new essay. A documented single command will regenerate the reported experiment results and analysis from the pinned inputs, subject to model access and the stated compute environment.

Store predictions and logs with reproducible identifiers; respect dataset and model licenses. Use the corpus only for this non-commercial research challenge, consistent with the brief; verify the applicable release terms before redistribution. Attribute the ELLIPSE corpus and do not redistribute restricted material or unnecessary demographic records. Never commit access tokens or credentials.

AI assistance will be disclosed in the required submission declaration, including assistance with research planning, implementation, debugging and writing as actually used. The candidate will verify all methods, code and conclusions.

If technical feasibility or organizer clarification requires changes, commit a dated amendment describing the original plan, change, reason and whether any results have already been seen. Do not overwrite or backdate the initial pre-registration. If the full planned evaluation cannot be completed within the deadline, report the actual sample size, unfinished runs and deviations transparently; any partial-sample results are exploratory, not a substitute for the preregistered full evaluation. No changes will be made solely to obtain favorable results.

## 13. References and resources

- Crossley, S. A., Tian, Y., Baffour, P., Franklin, A., Kim, Y., Morris, W., Benner, B., Picou, A., & Boser, U. (2023). Measuring second language proficiency using the English Language Learner Insight, Proficiency and Skills Evaluation (ELLIPSE) Corpus. *International Journal of Learner Corpus Research, 9*(2), 248–269. https://doi.org/10.1075/ijlcr.22026.cro
- ELLIPSE corpus and rubric: https://github.com/scrosseye/ELLIPSE-Corpus
- Qwen3-8B model card: https://huggingface.co/Qwen/Qwen3-8B
- Llama 3.1 8B Instruct model card: https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct
- Cohen, J. (1968). Weighted kappa: Nominal scale agreement with provision for scaled disagreement or partial credit. *Psychological Bulletin, 70*(4), 213–220. https://doi.org/10.1037/h0026256

