# Leave-one-perturbation-out ablation

| Files | Training P | Training N | Total |
| --- | ---: | ---: | ---: |
| [train_leave_one_perturbation_out.jsonl](train_leave_one_perturbation_out.jsonl) | 11,968 | 7,733 | 19,701 |
| `train_random_drop_seed*.jsonl` (101, 202, 303, 404, 505) | 11,968 each | 7,733 each | 19,701 each |

The study removal set drops 3,827 negatives that differed from a training positive in exactly one of the eight input fields. Each random-drop control removes the same number of negatives at random. All positives and the selected row order are retained; shared inputs now match the corrected [training set](../train.jsonl). The removal set was not recomputed after these input corrections.

Use the shared [holdout.jsonl](../holdout.jsonl): 1,320 P and 1,275 N (2,595 records). Dataset corrections do not rerun models or revise previously recorded comparisons.

The [preparation script](../../../src/mofinder/datasets/ablations.py) requires the original study inputs from the [private archive](https://github.com/zzhenglab/MOFinder-archive-20261101). Its holdout predates the current corrections.

```bash
python -m mofinder.datasets.ablations --output results/ablations
```
