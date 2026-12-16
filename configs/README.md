# Experiment configurations

`abstract_triage.json` records the settings used by the Python screening command.

| Setting | Purpose |
| --- | --- |
| `project_root` | Base directory, resolved relative to the configuration file; `".."` selects the repository root |
| `input_file`, `input_sheet` | Bibliographic table and optional worksheet |
| `ground_truth_file` | Human annotation reference |
| `prompt_file` | Screening prompt template |
| `output_root` | Default parent directory for new screening runs |
| `models` | Named model and reasoning settings |
| `benchmark_only`, `max_papers` | Publication selection |
| `n_rounds` | Number of independent prediction rounds |
| `max_concurrent`, `max_output_tokens`, `request_timeout`, `save_every` | Request scheduling and output limits |
| `bootstraps`, `statistics_seed` | Default statistical settings |

Input, prompt, and default output paths are resolved from `project_root`. Run screening with:

```bash
python -m mofinder.literature.triage screen --config configs/abstract_triage.json
```

Store personal configurations in `configs/local/`, which is excluded from Git. When copying a configuration from `configs/` directly into `configs/local/`, change `project_root` from `".."` to `"../.."` so its paths still resolve from the repository root. Use a fresh output directory when changing inputs, prompts, or model settings.

An explicit `--output-dir` selects a run directory. Add `--resume` only when continuing that existing run with the same configuration and inputs. Resume retains recorded attempts, including failures, and schedules only requests without a saved record. The [triage guide](../docs/triage.md) describes saved-run analysis and its statistical overrides.

Configurations for the downstream stages are listed below.

## Literature retrieval settings

`literature_retrieval.json` defines the article and SI inventories, neutral publisher profiles,
image directory, local calibration paths, and browser timing settings. The two
sections retain their original retry and journal-failure thresholds. Calibration
coordinates and remembered inventory paths are written locally under
`results/literature_retrieval/` when the desktop tools are used.

Run `python tools/literature_retrieval/fetch_papers.py --validate` or
`python tools/literature_retrieval/fetch_si.py --validate` to inspect the configured inputs
without opening a browser. See the [literature retrieval guide](../docs/literature_retrieval.md) for setup.

## Synthesis records and dataset preparation

| Configuration | Purpose |
| --- | --- |
| `document_matching.json` | Match local article and SI files against the selected inventory |
| `example_document_matching.json` | Match the included demonstration PDFs |
| `example_positive_extraction.json`, `example_negative_reconstruction.json` | Run positive extraction and negative reconstruction on the included demonstration pair, saving separate example results |
| `positive_extraction.json` | Model, document paths, prompts, concurrency, and saved positive outputs |
| `negative_reconstruction.json` | Negative reconstruction: planning and enumeration inputs and outputs |
| `negative_corrections.json` | DOI-specific enumeration rules |
| `curation.json` | Positive and negative curation paths and required molecular-weight lookup |
| `dataset_preparation.json` | Prepare final JSONL and split records from the included processed positive and negative CSVs and publication years |
| `dataset_preparation_from_curation.json` | Prepare a new dataset from generated positive and negative curation outputs |
| [`../benchmarks/mof_quest/22_questions.json`](../benchmarks/mof_quest/22_questions.json) | Shared 22-question panel used to select holdout clusters and evaluate models |
| `process_details.json` | Append vessel type, vessel volume in mL, and agitation to positive and negative records |
| `dataset_preparation_process_enrich.json` | Prepare the eleven-field version: original eight inputs plus vessel type, vessel capacity, and agitation |
| `dataset_preparation_process_enrich_9field.json` | Preserve the same train/holdout records and add only three-state `stirring` with a nine-field prompt |

Paths are relative to `project_root`. See [dataset preparation](../docs/datasets.md) for input and output options and the [workflow guide](../docs/workflow.md) for stage order.

## Model evaluation settings

| Configuration | Purpose |
| --- | --- |
| `holdout_evaluation.json` | Final holdout JSONL, model IDs, concurrency, seed, retry settings, and output names |
| `quest_evaluation.json` | Question definitions, classifier prompt, model groups, repeated rounds, and reasoning settings |

Model credentials are read from `OPENAI_API_KEY`; the API demo can request the key through a hidden prompt when a live run is enabled. Human analysis uses the anonymous files under `benchmarks/mof_quest/` and requires no credentials. See [evaluation](../docs/evaluation.md).
