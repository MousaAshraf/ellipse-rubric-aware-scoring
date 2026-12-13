# Does Rubric-Aware Prompting Improve Criterion-Level Essay Scoring?

**Mousa Ashraf** — Research Assistant (AI) take-home challenge, Center for Informatics Science (CIS), Nile University (CIS-AI-MER-01).

## Research question

Does providing the authentic, correctly aligned scoring rubric improve agreement with expert-rated analytic scores compared with providing only criterion names or deliberately misaligned rubric descriptors?

This study uses controlled zero-shot prompting. No model training or fine-tuning is performed.

> **Submission status: exploratory partial evaluation.** Frozen analysis cutoff: 13 December 2026, 14:57 UTC (16:57 Cairo), run `866839e75dcdcb0d`. The planned evaluation and repeat runs are incomplete. A separate post-cutoff interactive demo was smoke-tested by the candidate for all six model-condition combinations.

## Dataset

[English Language Learner Insight, Proficiency and Skills Evaluation (ELLIPSE) Corpus](https://github.com/scrosseye/ELLIPSE-Corpus), pinned revision `710963bbf1acf23a28e40643d9f937d06f047dd4`.

| Partition | Essays | Purpose |
|---|---:|---|
| Official train (development) | 3,911 | Engineering checks and development-median baseline |
| Official test (fixed evaluation subset) | 1,297 | Held-out scoring evaluation |
| Remaining official test | 1,274 | Unused |
| Total | 6,482 | Final reliable corpus |

The official partition boundary is preserved. The fixed evaluation subset is selected using seed 42; a 100-essay repeat subset is selected using seed 123. Human reference scores are not included in inference prompts.

Six analytic criteria are assessed: cohesion, syntax, vocabulary, phraseology, grammar, and conventions. Scores range from 1.0 to 5.0 in 0.5-point increments.

## Experimental design

| Model | Checkpoint |
|---|---|
| Qwen3-8B | `Qwen/Qwen3-8B` |
| Llama 3.1-8B-Instruct | `meta-llama/Llama-3.1-8B-Instruct` |

Exact model revisions and generation configuration are frozen in [configs](configs/). Inference uses BF16 without quantization, one model resident on a CUDA GPU at a time, batch size four for the main run, native chat templates, and no essay truncation. Qwen thinking mode is disabled. The primary generation seed is 42; repeat seeds 43 and 44 were planned but not completed.

| Condition | Scoring guidance |
|---|---|
| Full rubric (F) | Authentic ELLIPSE rubric, including 30 integer-level descriptors and published glossary |
| Names only (N) | Six criterion names, without descriptions or glossary |
| Shuffled rubric (S) | Same glossary and descriptor word content as F, but all 30 descriptor-to-level associations are deranged within criteria using a fixed seed |

The prompt skeleton, essay, score range, and JSON schema remain fixed across conditions. Full vs. shuffled controls rubric word content, but not every token-position effect. Full vs. names also changes prompt length.

See [rubric engineering](docs/RUBRIC_ENGINEERING.md), [rubric protocol note](docs/RUBRIC_PROTOCOL_NOTE.md), and [original preregistration](PREREGISTRATION.md).

## Scoring pipeline

1. Render the frozen zero-shot prompt and essay using the selected model's chat template.
2. Generate one structured JSON response covering all six criteria.
3. Validate the scores, confidence values, exact quotations and justification fields.
4. Store a resumable batch checkpoint for main inference.
5. Compare predictions with held-out human labels using the analysis notebook.

Each criterion has a numeric score, self-reported confidence, a short verbatim evidence quotation and a justification. Exact quote matching is not semantic evidence validation. No invalid output is silently repaired or clipped.

Evaluation uses macro quadratic weighted kappa (QWK; higher is better) and macro mean absolute error (MAE; lower is better), 10,000 paired essay bootstrap replicates, 10,000 paired permutation replicates, and Holm adjustment within prespecified test families. A development-only median baseline predicts 3.0 for each criterion.

## Submission results

| Coverage | Result |
|---|---:|
| Planned evaluation essays | 1,297 |
| Matched attempted essays (all six model-condition combinations) | 800 (61.7%) |
| Common-valid essays per criterion | 635 |
| Completed batch checkpoints | 1,292 / 2,250 (57.4%) |
| Repeat runs (seeds 43 and 44) | Not completed |

The main comparison uses the common-valid sample of 635 essays per criterion, from 800 matched attempted essays. Results below are exploratory, not a completed confirmatory evaluation.

| Model | Condition | Macro-QWK ↑ | Macro-MAE ↓ |
|---|---|---:|---:|
| Qwen3-8B | Full rubric | **0.1622** | **0.8567** |
| Qwen3-8B | Names only | 0.0960 | 1.2129 |
| Qwen3-8B | Shuffled rubric | 0.0529 | 1.0529 |
| Llama 3.1-8B-Instruct | Full rubric | **0.2311** | **0.8469** |
| Llama 3.1-8B-Instruct | Names only | 0.0960 | 1.2845 |
| Llama 3.1-8B-Instruct | Shuffled rubric | 0.0652 | 1.1088 |
| Development median | Non-LLM baseline | 0.0000 | **0.4879** |

Bold values highlight the best condition within each LLM, or the overall lowest MAE for the median baseline.

![Macro-QWK with 95% bootstrap intervals on the submission snapshot](results/final_analysis/macro_qwk.png)

![Macro-MAE with 95% bootstrap intervals on the submission snapshot](results/final_analysis/macro_mae.png)

### Paired QWK contrasts

| Model | Contrast | Improvement | 95% CI | Holm-adjusted p |
|---|---|---:|---|---:|
| Qwen | Full vs. names (primary) | +0.0662 | [0.0493, 0.0835] | 0.0002 |
| Llama | Full vs. names (primary) | +0.1351 | [0.1128, 0.1571] | 0.0002 |
| Qwen | Full vs. shuffled (secondary) | +0.1093 | [0.0914, 0.1278] | 0.0004 |
| Llama | Full vs. shuffled (secondary) | +0.1659 | [0.1419, 0.1901] | 0.0004 |

Correct rubric guidance improved both QWK and MAE relative to the other conditions within each model on this partial sample. However, absolute QWK remained low, and the median baseline outperformed every LLM condition on MAE. Correct rubric guidance does not establish readiness for operational grading.

The complete submitted aggregate tables, sensitivity analyses, coverage, and snapshot provenance are in [results/final_analysis](results/final_analysis/).

### Manual evidence audit

The candidate reviewed 106 outputs from 21 essays in an earlier snapshot: 36 reasonably supportive, 44 relevant but insufficient, 21 absent/non-verbatim, and 5 verbatim but irrelevant. The later submission snapshot contains 134 available audit rows, but these additional rows were not incorporated into the completed review. This is an exploratory single-reviewer audit with AI-assisted category interpretation, not an independent multi-rater validation. See [aggregate audit results](results/manual_audit/).

## Repository structure

```text
configs/                     Frozen settings, model revisions and metadata
data/splits/                 Frozen essay ID manifests
docs/                        Rubric notes, deviations, demo/reproduction and AI declaration
notebooks/
  01_dataset_exploration.ipynb
  02_rubric_preparation.ipynb
  03_model_benchmark.ipynb
  04_heldout_inference.ipynb
  05_statistical_analysis.ipynb
  06_live_demo.ipynb
prompts/                     Frozen prompt skeleton and condition blocks
rubrics/                     Rubric JSON and derangement mapping
scripts/                     Reproduction and manual audit analysis
src/                         Rubric preparation and inference/scoring code
results/
  benchmark/                 Benchmark artifacts
  final_analysis/            Frozen aggregate submission results
  manual_audit/               Earlier evidence audit aggregates
PREREGISTRATION.md            Original research plan
```

Raw and processed essay texts, private audit worksheets and raw inference checkpoints are not included as public submission artifacts.

## Reproduction

See [demo and reproduction instructions](docs/DEMO_AND_REPRODUCTION.md) for prerequisites, paths and workflow. The notebooks are designed for Google Colab; the project directory used in the demo is `/content/drive/MyDrive/ellipse_research`. Prepare the repository and corpus inputs as documented there. The Llama checkpoint requires authorized Hugging Face access; store a read token as the Colab secret `HF_TOKEN`, never in repository code or outputs.

Run the dataset, rubric and benchmark notebooks in order, then the checkpointed held-out inference notebook. The frozen settings and released manifests identify the submitted snapshot. Use the original private checkpoints to rerun the statistical analysis for that exact snapshot, or regenerate predictions from the pinned inputs and settings; a fresh inference run may not be bitwise identical. The full end-to-end reproduction has not been verified.

To inspect the submission without a GPU, start with [summary.json](results/final_analysis/summary.json), [coverage.csv](results/final_analysis/coverage.csv), [bootstrap_metrics.csv](results/final_analysis/bootstrap_metrics.csv) and [paired_permutation_tests.csv](results/final_analysis/paired_permutation_tests.csv).

## Live demo

Open [06_live_demo.ipynb](notebooks/06_live_demo.ipynb) in Google Colab using an L4 or A100 GPU with native BF16 support. Do not run it in the same GPU session as active experimental inference. Mount Drive, configure the project path and secret, and run the setup and scorer cells.

- Set `MODEL = "llama"` or `MODEL = "qwen"` in the model-loading cell. Rerunning that cell releases the previous scorer before loading the selected model.
- Enter a new or synthetic essay and select Full rubric, Criterion names only, or Shuffled rubric.
- Click **Score essay** to generate the six criterion scores, confidence values, exact-quote validation, evidence and justifications.
- The demo uses batch size one and does not read evaluation labels or write held-out inference checkpoints.

**Post-cutoff functional validation:** the candidate reported a successful live demo smoke test for each of the three conditions with both models. The three Llama runs shown during validation returned valid JSON and exact quotations for all six criteria. These are functional checks, not scoring-accuracy tests or additional held-out evaluation data.

## Limitations and transparency

- GPU/runtime constraints prevented completion of the preregistered evaluation and repeat-run stability analysis.
- Condition-dependent missing outputs and incomplete coverage may bias estimates.
- Human-to-human matched QWK/MAE analysis was not completed; published reliability statistics are contextual only.
- Self-reported confidence and verbatim evidence do not establish semantic validity.
- Public-corpus pretraining contamination, model training, templates and prompt sensitivity may affect results.
- The design does not isolate model architecture as a causal factor.
- The work is limited to the evaluated English learner-writing task and is not validated for high-stakes grading.

The original preregistration is retained. See [preregistration deviations](docs/PREREGISTRATION_DEVIATIONS.md) and [AI tools declaration](docs/AI_TOOLS_DECLARATION.md) (ChatGPT and Google Gemini).

## Dataset citation

Crossley, S. A., et al. (2023). Measuring second language proficiency using the English Language Learner Insight, Proficiency and Skills Evaluation (ELLIPSE) Corpus. *International Journal of Learner Corpus Research, 9*(2), 248–269. [DOI: 10.1075/ijlcr.22026.cro](https://doi.org/10.1075/ijlcr.22026.cro). Corpus: CC BY 4.0.

## Author

Mousa Ashraf — Nile University.
