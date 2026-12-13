# Live demo and reproduction

## Demo (Google Colab)
1. Open `notebooks/06_live_demo.ipynb` in a **separate** L4 or A100 runtime, or use the GPU after the experiment finishes. Do not run the demo in the same GPU session as active inference.
2. Make sure the frozen project is at `/content/drive/MyDrive/ellipse_research`. Set `HF_TOKEN` in Colab Secrets and enable notebook access. The Meta Llama model requires granted Hugging Face access.
3. Run setup and load one model. The default is Llama 3.1 8B Instruct; choose Qwen3-8B to demonstrate the other scorer. The choice affects only the demo, not experimental results.
4. Paste a new essay, choose a rubric condition, and click Score essay. Inspect all six criterion scores, confidence, exact quote and justification. A malformed response is flagged, not repaired. Confidence is self-reported; an exact quote does not establish relevance.
5. If the widget does not render, uncomment the direct function cell. Load the model before the interview and test on a synthetic essay. Do not use this for high-stakes decisions.

## CLI demo
With model dependencies installed and a BF16-capable CUDA GPU:
```bash
python src/scorer.py --project . --model llama --condition full_rubric --essay-file new_essay.txt
```
Use environment variable `HF_TOKEN` (never commit it). This scores one essay and prints JSON without touching experimental checkpoints.

## Reproduction
Copy the original dataset from its pinned source, then prepare the frozen inputs using the committed data preparation notebook. Place the processed inputs/labels and original split IDs under `data/`, the frozen configs under `configs/`, the rubric and prompts under `rubrics/` and `prompts/`, and the benchmark reports under `results/benchmark/`. Keep the original hash-verified artifacts unchanged.

Install the dependencies in the experiment configuration; use the matching CUDA PyTorch build for full inference. On CPU, analysis uses NumPy, pandas, matplotlib and IPython.

Rebuild tables, tests and plots from saved checkpoint files:
```bash
python scripts/reproduce.py --project . --stage analysis
```
Run the full remaining inference plan and then analysis, with the frozen GPU/software environment and access to both pinned models:
```bash
python scripts/reproduce.py --project . --stage all --confirm-frozen
```
The full command requires prepared inputs, original committed frozen configuration, a supported GPU and sufficient compute. It skips already completed checkpoints. For a project outside the repository root, add `--notebooks /path/to/repository/notebooks`. On Colab, the notebooks can also be executed directly. No bitwise identity across different hardware/runtime versions is guaranteed. If the inference was interrupted, analysis uses all common attempted essays in the snapshot, labels the incomplete evaluation exploratory, and reports coverage. Do not call a later snapshot the originally submitted snapshot; preserve the final submission's file manifest and hashes. The automatic analysis does not replace the manual evidence audit.

## What to include in Git
Commit `src/scorer.py`, `scripts/reproduce.py`, `notebooks/05_statistical_analysis.ipynb`, `notebooks/06_live_demo.ipynb`, this document, and aggregate analysis results (CSV/JSON and plots). Keep raw prediction evidence, private audit sheets, corpus essays, access tokens and model weights private. Keep the initial preregistration in history and document any deviations.
