# Data curation demonstration

Curate 174 positive extraction records from 38 publications using the main MOFinder curation functions. The demonstration includes raw records, the full-dataset processed records for the same publications, and the expected output.

## Run

From the repository root, with Python 3.10 or later:

```bash
python -m pip install -e ".[curation,datasets]"
python Demo/01_data_curation/mof_data_curation_demo.py --check
```

The script runs on a standard CPU and requires no API key or article PDFs. It normalizes reagent names, formulas, amounts, temperatures, and durations to produce the processed positive table. A typical run takes less than one minute.

For an interactive walkthrough with saved outputs, install `python -m pip install -e ".[curation,datasets,notebook]"` and open [curate and verify positive synthesis records](mof_data_curation_demo.ipynb). The implementation is in [the demonstration script](mof_data_curation_demo.py) and [the main curation functions](../../src/mofinder/curation/pipeline.py); the [curation guide](../../docs/curation.md) describes their use.

## Files

| Location | Contents |
| --- | --- |
| [input/mof_extraction.csv](input/mof_extraction.csv) | Raw extraction records with document-availability flags |
| [input/linker_molecular_weights.csv](input/linker_molecular_weights.csv) | Headerless linker-name/MW lookup used for amount conversion |
| [../../data/organic_linker_info/linker_prime_corrections.json](../../data/organic_linker_info/linker_prime_corrections.json) | Exact DOI/name prime restorations shared with the main curation workflow |
| [reference/processed_positive_supplied.csv](reference/processed_positive_supplied.csv) | Corresponding records from the full-corpus processed positive table |
| [expected/mof_extraction_6.csv](expected/mof_extraction_6.csv) | Regenerated processed positive output, containing 146 records |
| [config.json](config.json) | Input paths and output directory |

The script writes CSVs, previews, and a summary to `outputs/`. Each run also has a snapshot in `run_history/`.

## Verify and inspect a saved run

Use `--check` or the notebook’s **Verify against expected output** section to compare results with `expected/`. The full-corpus reference can differ because some filters depend on the sample. See the [recorded runs](recorded_runs/README.md) for examples.

## Continue to dataset preparation

```bash
python Demo/02_dataset_preparation/mof_dataset_preparation_demo.py --positive-csv Demo/01_data_curation/outputs/mof_extraction_6.csv --check
```

For another input table, update `config.json` or pass `--config`. Paths in the configuration are relative to that file. Use `--output-dir` to write a separate run. The expected-output check applies to the bundled demonstration inputs.
