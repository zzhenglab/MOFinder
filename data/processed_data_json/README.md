# Processed-data training and holdout JSONL

Training and holdout files prepared from the [processed positive and negative records](../processed_data/README.md).

| File | Contents |
| --- | --- |
| [train.jsonl](train.jsonl) | Fine-tuning training records |
| [holdout.jsonl](holdout.jsonl) | Holdout records for model evaluation |
| [holdout_smiles.jsonl](holdout_smiles.jsonl) | SMILES version for baseline testing |
| [class_map.json](class_map.json) | P = success; N = failure |

`holdout_smiles.jsonl` contains the same 2,595 records, labels and numerical conditions for baseline testing. Its four chemical fields are arrays of unique canonical SMILES; `[]` means no reagent. Each array item retains its reagent-level grouping, including salt or hydrate fragments. The SMILES version includes 19 assumption-affected records and other partial/component representations; the arrays do not imply complete material structures.

| Partition | P | N | Total | Clusters |
| --- | ---: | ---: | ---: | ---: |
| Training | 11,968 | 11,560 | 23,528 | 11,153 |
| Holdout | 1,320 | 1,275 | 2,595 | 1,232 |

Each JSONL record contains system, user, and assistant messages. The user message contains eight reaction-condition fields; the assistant answer is `P` or `N`. Training and holdout use separate chemistry clusters, with a P:N ratio of 88:85 in each partition. See [split preparation](../../docs/datasets.md) for the filtering and grouping rules.

## Process-enriched dataset

[processed_enrich_11field/](processed_enrich_11field/README.md) adds `vessel_type`, `vessel_volume_mL`, and `agitation`. All eight shared inputs, record order, and labels match the current training and holdout files.

[processed_enrich_9field/](processed_enrich_9field/README.md) adds only `stirring` (`yes`, `no`, or `not reported`) to the original eight inputs, with a corresponding nine-field system prompt.

## Publication-year splits

- [year_split_4/](year_split_4/README.md): four individual time blocks and two cumulative training subsets.
- [year_split_5/](year_split_5/README.md): five individual time blocks and three cumulative training subsets.

Both sets use the same [holdout](holdout.jsonl).

## Training-data ablations

- [artificial_perturbation/](artificial_perturbation/README.md): field-matched and count-matched training sets replacing reconstructed negatives with artificial perturbations of training positives.
- [leave_one_perturbation_out/](leave_one_perturbation_out/README.md): one training set removing single-field negative neighbors and five equally sized random-drop controls.

Both controls use the shared holdout. See [calibration results](../../benchmarks/reaction_holdout/calibration/README.md) for differences between current inputs and earlier evaluations.

## Training and test visualization

![Training and test synthesis records](../../docs/dataset_analysis/figures/Figure_D10_training_test_tsne.png)

The [analysis notebook](../../Demo/04_dataset_analysis/dataset_analysis.ipynb) generates these plots; test panels use the holdout partition above.

## Regenerate from processed data

From the repository root:

```bash
python -m mofinder.datasets.prepare prepare --config configs/dataset_preparation.json
```

See [dataset preparation](../../docs/datasets.md) for input options and output locations.

## Source rows for regenerated datasets

Each new split has its own `mof_ft_split_assignments.csv` and `mof_ft_split_summary.json`. Process enrichment requires the assignments from the same run as the baseline JSONL.

## Use the final records

Training instructions:

- [GPT-4.1 in the OpenAI dashboard](../../docs/training_openai.md): upload the training JSONL and enter the recorded hyperparameters.

See [holdout evaluation](../../docs/holdout_evaluation.md) to evaluate a configured model. Live evaluation sends only the system instruction and reaction conditions; the reference answer stays local for scoring.
