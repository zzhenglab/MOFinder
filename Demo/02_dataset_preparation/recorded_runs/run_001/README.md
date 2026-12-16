# Dataset preparation: recorded run

These checks passed when the run was recorded. Metal concentrations differ from the current reference. Use [the demo](../../README.md) with `--check` for a current comparison.

| Output | Expected rows | Actual rows | Check |
| --- | ---: | ---: | --- |
| [mof_ft_train.jsonl](outputs/mof_ft_train.jsonl) | 252 | 252 | PASS |
| [mof_ft_holdout.jsonl](outputs/mof_ft_holdout.jsonl) | 28 | 28 | PASS |
| [mof_ft_class_map.json](outputs/mof_ft_class_map.json) | JSON values | JSON values | PASS |
| [demo_summary.json](outputs/demo_summary.json) | JSON values | JSON values | PASS |
| [mof_ft_split_assignments.csv](outputs/mof_ft_split_assignments.csv) | 280 | 280 | PASS |

- [Demonstration notebook](../../mof_dataset_preparation_demo.ipynb)
- [Output files](outputs/)
- [Run details](run_record.json)
- [Console log](run.log)
