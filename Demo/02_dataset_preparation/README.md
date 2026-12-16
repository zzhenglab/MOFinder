# Dataset preparation demonstration

Prepare condition-classification training and holdout files from 146 processed positive records and 175 processed negative records. The demo uses the same [preparation code](../../src/mofinder/datasets/prepare.py) as the full dataset.

## Run

From the repository root, with Python 3.10 or later:

```bash
python -m pip install -e ".[curation,datasets]"
python Demo/02_dataset_preparation/mof_dataset_preparation_demo.py --check
```

The bundled positive input matches the expected output of the [data curation demonstration](../01_data_curation/README.md). To use a freshly generated data curation output:

```bash
python Demo/01_data_curation/mof_data_curation_demo.py --check
python Demo/02_dataset_preparation/mof_dataset_preparation_demo.py --positive-csv Demo/01_data_curation/outputs/mof_extraction_6.csv --check
```

The demonstration runs on a CPU without API access, typically in less than one minute. For an interactive walkthrough with saved outputs, install the `notebook` extra and open [prepare and verify training and holdout datasets](mof_dataset_preparation_demo.ipynb). The implementation is in [the demonstration script](mof_dataset_preparation_demo.py) and [the main dataset preparation code](../../src/mofinder/datasets/prepare.py); the [dataset guide](../../docs/datasets.md) describes their use.

The notebook previews two P and two N records per split, including their source rows, DOIs, conditions, and JSON. Change `N_PER_LABEL` to adjust the sample size.

## Inputs and settings

| File | Contents |
| --- | --- |
| [input/processed_positive.csv](input/processed_positive.csv) | Processed positive records from the data curation demonstration |
| [input/processed_negative.csv](input/processed_negative.csv) | Up to ten processed negative records per selected publication |
| [input/publication_years.csv](input/publication_years.csv) | DOI-to-year mapping for the selected publications |
| [config.json](config.json) | Seed, split targets, paths, and balancing settings |
| [reaction-prediction prompt](../../prompts/training/reaction_prediction.txt) | System message used in the JSONL records; shared with MOF Quest evaluation and HPC training |

The demo uses seed 42 and reserves no benchmark questions. See the [dataset guide](../../docs/datasets.md) for the full split settings.

## Expected output

| Partition | P | N | Total |
| --- | ---: | ---: | ---: |
| Training | 108 | 144 | 252 |
| Holdout | 12 | 16 | 28 |

The partitions share no chemistry clusters. Each has a P:N ratio of 3:4. The `outputs/` directory contains the JSONL files, year subsets, class map, split assignments, and summaries.

## Verify and inspect a saved run

The [expected](expected/) folder contains the reference JSONL files, class map, split assignments, and summary. `--check` and the notebook's **Verify against expected output** section compare the generated files with these references.

Each run saves a snapshot and verification results in `run_history/`. Example outputs are available in [recorded runs](recorded_runs/README.md).

To run another dataset, supply a separate `--config` file and use `--output-dir` for its outputs. The expected-output check applies to the bundled demonstration inputs.
