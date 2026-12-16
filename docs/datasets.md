# Dataset preparation

Use the [released JSONL files](../data/processed_data_json/README.md) to work with the published split. To create a new split from [processed records](../data/processed_data/README.md), run the following commands from the repository root.

```bash
python -m pip install -e ".[datasets]"
python -m mofinder.datasets.prepare validate --config configs/dataset_preparation.json
python -m mofinder.datasets.prepare prepare --config configs/dataset_preparation.json
```

`validate` checks the inputs without writing files. `prepare` writes to `results/datasets/conditions/` by default. Use `--output-dir` for a separate run. See the [offline demo](../Demo/02_dataset_preparation/README.md) or [implementation](../src/mofinder/datasets/prepare.py).

## Input selection

Paths are relative to `project_root` in [dataset_preparation.json](../configs/dataset_preparation.json).

| Input | Default | Role |
| --- | --- | --- |
| Processed positive CSV | `data/processed_data/processed_positive.csv` | Successful syntheses, labelled P |
| Processed negative CSV | `data/processed_data/processed_negative.csv` | Enumerated unsuccessful conditions, labelled N |
| Publication metadata | `data/processed_data/publication_years.csv` | DOI-to-year mapping |
| Reaction-prediction prompt | `prompts/training/reaction_prediction.txt` | System message shared with MOF Quest and HPC training |
| Benchmark conditions | `benchmarks/mof_quest/22_questions.json` | 22 question inputs reserved for holdout when matched |

Publication metadata may be CSV or Excel and must include `DOI` and `Publication Year`. For [newly curated tables](curation.md#prepare-final-jsonl), use `configs/dataset_preparation_from_curation.json`.

## Input features and filters

Each example pairs a system prompt and eight reaction conditions with the answer `P` or `N`. The conditions are metal precursor, linker, modulator, solvent, metal concentration, metal-to-linker ratio, temperature, and time.

Records need a metal, linker, solvent, and at least two of concentration, ratio, and temperature. The default configuration removes duplicate inputs and favors `P` when labels conflict.

## Holdout and benchmark protection

The default split groups records by metal precursor, linker set, and solvent set. It targets a 10% holdout, reserves clusters matching benchmark questions, and balances the P:N ratio across partitions.

Training and holdout share no clusters or identical condition inputs. Records from the same paper or parent synthesis can appear in both partitions. The split measures generalization across chemistry clusters.

## Outputs

| File | Contents |
| --- | --- |
| `mof_ft_train.jsonl` | Full training set |
| `mof_ft_holdout.jsonl` | Cluster-disjoint holdout |
| `mof_ft_class_map.json` | P = success, N = failure |
| `mof_ft_split_assignments.csv` | Retained source row IDs, DOI, input/cluster keys, labels, and partition |
| `mof_ft_split_summary.json` | Split settings, coverage, and counts |
| `mof_cls_train_<years>.jsonl` | Four contiguous year bins and cumulative bins 1–2 and 1–3 |
| `mof_cls_train_5periods_<years>.jsonl` | Five contiguous year bins and cumulative bins 1–2, 1–3, and 1–4 |

The [four-period](../data/processed_data_json/year_split_4/README.md) and [five-period](../data/processed_data_json/year_split_5/README.md) subsets use training records with known years. They share the existing holdout and do not provide a chronological test.

## Processed input validation

The current input tables contain 15,340 positive and 14,081 negative records before filtering. Check each new run against its own split summary.

## Final JSONL and split records

| Released file | P | N | Total |
| --- | ---: | ---: | ---: |
| [Training](../data/processed_data_json/train.jsonl) | 11,968 | 11,560 | 23,528 |
| [Holdout](../data/processed_data_json/holdout.jsonl) | 1,320 | 1,275 | 2,595 |

Regenerating JSONL from current CSVs can produce a different split. Use assignments only with the inputs and JSONL files from the same run.
