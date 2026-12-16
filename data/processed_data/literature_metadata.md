# Literature metadata

[literature_metadata.csv](literature_metadata.csv) contains six screening fields for 13,770 papers across 13,773 rows.

| Field | Role |
| --- | --- |
| DOI | Match bibliographic records to the reference |
| Article Title | Prompt input |
| Source Title | Prompt input |
| Author Keywords | Prompt input |
| Keywords Plus | Prompt input |
| Abstract | Prompt input; required to schedule screening |

Three DOIs have conflicting entries.

| DOI | Conflicting fields |
| --- | --- |
| `10.1021/acs.chemmater.2c00846` | Abstract; Keywords Plus |
| `10.1021/acs.inorgchem.2c04233` | Abstract; Keywords Plus |
| `10.1039/c2sc20344h` | Abstract |

All are outside the 478-paper reference, so the default benchmark scope is unaffected. Whole-corpus screening stops with a duplicate-conflict error until these records are reconciled.

## Publication years

[publication_years.csv](publication_years.csv) pairs each DOI with its publication year for [dataset preparation](../../docs/datasets.md). The [data inventory](../manifest.json) lists both exports.
