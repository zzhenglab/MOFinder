# Data curation

The [curation pipeline](../src/mofinder/curation/pipeline.py) prepares positive and reconstructed negative records for [dataset preparation](datasets.md). Try the [offline demo](../Demo/01_data_curation/README.md) to check a small sample.

## Inputs

Paths in [curation.json](../configs/curation.json) are relative to `project_root`.

| Input | Default location |
| --- | --- |
| Positive extraction | `results/extraction/positive/mof_extraction.csv` |
| Enumerated negative records | `results/extraction/negative/mof_extraction_failures_enum.csv` |
| Linker molecular weights | `data/organic_linker_info/linker_molecular_weights.csv` |

The [linker lookup](../data/organic_linker_info/README.md) is a headerless UTF-8 CSV with names and molecular weights in g/mol. Linker masses need a known molecular weight for conversion. Reported molar amounts can be used directly.

## Run

```bash
python -m pip install -e ".[curation]"
python -m mofinder.curation validate-inputs --config configs/curation.json
python -m mofinder.curation run --config configs/curation.json --mode both
```

Use `--mode positive` or `--mode negative` to run one branch. For a single stage, supply `--stage` after its prerequisite stages have run.

```bash
python -m mofinder.curation run --mode positive --stage linkers
python -m mofinder.curation report --mode positive
```

## Operations and outputs

Find each branch under `results/curation/positive/` or `results/curation/negative/`. The file prefixes are `mof_extraction` and `mof_extraction_failures_enum`, respectively. Read CSVs with `utf-8-sig`. Each branch includes a manifest with file paths and row counts.

Use `--no-reports` to skip text reports or `--plots` to save histograms with the `plotting` extra installed.

| Operation | Suffix | Behavior |
| --- | --- | --- |
| `initial` | `_1.csv` | Check required fields and normalize reaction conditions |
| `metals` | `_2.csv` | Standardize precursors and amounts |
| `linkers` | `_3.csv` | Resolve linker names and units |
| `solvents` | `_4.csv` | Standardize solvent names and volumes |
| `features` | `_5.csv` | Calculate metal-to-linker ratio and metal concentration in mM |
| `connectivity` | Updates `_5.csv` | Classify connectivity |
| `descriptions` | `_6.csv` | Add MOF descriptions and metal information |

The CSV column `metel_concnertation` retains its original spelling for compatibility. The current formula parser handles hydrate coefficients differently from the original release, so recalculated amounts, ratios, and concentrations can differ.

## Reaction-time text

Reported numeric durations take precedence. The [time parser](../src/mofinder/curation/times.py) fills missing hours from supported phrases, using the upper end of ranges. The original text remains available.

## Positive and negative differences

The two branches use different temperature filters, pore-size thresholds, linker aliases, and description rules. See the [curation modules](../src/mofinder/curation/) for each branch.

### Publication-specific prime restoration

The default [configuration](../configs/curation.json) applies [linker spelling corrections](../data/organic_linker_info/linker_prime_corrections.json) by DOI and name. To apply them to an existing negative table, write a separate CSV.

```bash
python -m mofinder.curation.linker_primes data/processed_data/processed_negative.csv results/local/negative_prime_corrected.csv --lookup data/organic_linker_info/linker_prime_corrections.json
```

Point `negative_csv` in a local dataset configuration to the corrected file and choose a new `output_dir`. Changes to linker names can affect the split.

## Prepare final JSONL

Use [the curation output configuration](../configs/dataset_preparation_from_curation.json) to prepare training and holdout files from both branches.

```bash
python -m mofinder.datasets.prepare validate --config configs/dataset_preparation_from_curation.json
python -m mofinder.datasets.prepare prepare --config configs/dataset_preparation_from_curation.json
```

To use the bundled tables directly, follow the [dataset guide](datasets.md).

## Verification

Run the [data curation demo](../Demo/01_data_curation/README.md) with `--check` to compare its results with the expected output.
