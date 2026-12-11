# Rubric engineering

Source: Crossley, S. A., Tian, Y., Baffour, P., Franklin, A., Kim, Y., Morris, W., Benner, B., Picou, A., & Boser, U. (2023). Measuring second language proficiency using the English Language Learner Insight, Proficiency and Skills Evaluation (ELLIPSE) Corpus. *International Journal of Learner Corpus Research, 9*(2), 248–269. https://doi.org/10.1075/ijlcr.22026.cro

Official corpus: https://github.com/scrosseye/ELLIPSE-Corpus/tree/710963bbf1acf23a28e40643d9f937d06f047dd4 ; the upstream README states CC BY 4.0. This research use is noncommercial. The rubric outputs reproduce the official analytic rubric with documented formatting-only normalization and three split-word repairs; the shuffled variant deliberately reassigns descriptors. See RUBRIC_PROTOCOL_NOTE.md.

The notebook regenerates all rubric JSON, text blocks, shared prompts and provenance metadata on CPU, without any model calls or essay inputs. It is standalone. Run all cells after setting the Drive project path if needed. Review the source-to-JSON mapping and organizer clarification before freezing the experiment.

Alternatively, from the repository root:
```bash
python -m pip install python-docx==1.2.0
python src/rubric_engineering.py --source data/raw/ELL_Rubrics.docx --project .
```
The source is fetched at the pinned revision if absent, and verified by SHA-256.

## Integration
- rubrics/full_rubric.json, names_only.json, shuffled_rubric.json: three conditions, identical criterion order; glossary only for full and shuffled.
- rubrics/shuffle_mapping.json: displayed level -> original descriptor level. Never send this mapping to the LLM.
- prompts/full_rubric.txt, names_only.txt, shuffled_rubric.txt: rubric blocks, not complete standalone prompts.
- prompts/system_prompt.txt, prompt_template.txt: shared messages. Use string.Template substitution for rubric_block and essay (not .format, and do not include human labels). Apply native chat templates in inference.
- configs/rubric_metadata.json: source/file hashes, normalization audit, deterministic seed, validation checks.
- src/rubric_engineering.py: import build_messages(essay, condition) for the prompt builder.
- docs/RUBRIC_PROTOCOL_NOTE.md: review and commit this implementation clarification before held-out inference. Preserve the initial pre-registration.

There are no real essay texts, reference labels, weights or credentials in this package. The generated JSON and blocks contain only rubric content. Do not send metadata or condition names to models. The code validates rubric structure, descriptor moves, content preservation, and shared prompt skeleton. It does not benchmark GPU memory, inference speed, JSON output reliability, model agreement or performance.
