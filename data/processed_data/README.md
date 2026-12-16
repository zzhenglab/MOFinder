# Processed data

Start with the processed positive and negative synthesis records below to prepare the [final training and holdout JSONL](../processed_data_json/README.md). Literature metadata and publication years are kept alongside these inputs.

| File or folder | Contents | Rows |
| --- | --- | ---: |
| [processed_positive.csv](processed_positive.csv) | Processed positive synthesis records from 4,568 papers | 15,340 |
| [processed_negative.csv](processed_negative.csv) | Processed negative synthesis records, including reconstructed conditions | 14,081 |
| [publication_years.csv](publication_years.csv) | Publication years for 13,770 papers, used for dataset preparation | 13,773 |
| [literature_metadata.csv](literature_metadata.csv) | Six bibliographic fields for 13,770 papers, used for abstract screening | 13,773 |
| [positive_extraction_200.csv](positive_extraction_200.csv) | Raw model extraction records for the [200-paper benchmark](../../benchmarks/positive_extraction/README.md) | 913 |
| [negative_extraction_gpt55_xhigh.csv](negative_extraction_gpt55_xhigh.csv) | Raw negative reconstruction records for the [100-paper benchmark](../../docs/negative_extraction.md#benchmark-evaluation), gpt-5.5 with extra high reasoning | 1,128 |
| [negative_extraction_gpt55_none.csv](negative_extraction_gpt55_none.csv) | Raw negative reconstruction records for the same benchmark, gpt-5.5 without reasoning | 1,295 |
| [literature_retrieval/](literature_retrieval/README.md) | Article and supporting-information inventories for 7,435 retained papers | 7,437 each |
| [with_process_details/](with_process_details/README.md) | Positive/negative tables with cleaned vessel type, capacity, and agitation | 15,340 / 14,081 |
| [transfer/](transfer/) | Raw positive-extraction and negative-reconstruction outputs for other materials classes | 652 / 309 |

Paper counts use normalized unique DOIs. The bibliography and retrieval inventories preserve duplicate source rows; the `Rows` column reports those stored rows.

## Materials transfer

| Materials class | Positive extraction | Negative reconstruction |
| --- | ---: | ---: |
| Gold colloids | [187](transfer/gold_colloids_positive.csv) | [116](transfer/gold_colloids_negative.csv) |
| Bulk metal-halide perovskite single crystals | [77](transfer/perovskites_positive.csv) | [46](transfer/perovskites_negative.csv) |
| Zeolites | [388](transfer/zeolites_positive.csv) | [147](transfer/zeolites_negative.csv) |

These files contain raw model outputs. In the negative records, `value_source` distinguishes reported conditions from estimates. See the [publication list](literature_retrieval/doi_other_materials_transfer.csv) for DOIs.

## Dataset analysis

Explore reaction conditions, material properties, and the training and holdout split in the [figure gallery](../../docs/dataset_analysis/README.md) or [analysis notebook](../../Demo/04_dataset_analysis/dataset_analysis.ipynb).

## Prepare the final JSONL

From the repository root:

```bash
python -m mofinder.datasets.prepare prepare --config configs/dataset_preparation.json
```

Find the new files under `results/datasets/conditions/`. See [dataset preparation](../../docs/datasets.md) for input options and [curation](../../docs/curation.md#publication-specific-prime-restoration) for linker spelling corrections.

## Schema and provenance

The positive and negative tables have 83 and 76 columns, respectively. Negative records include the reconstruction rationale and parent index. Read both CSVs with `utf-8-sig`.

See [literature metadata](literature_metadata.md) for DOI conflicts and publication years, and the [data inventory](../manifest.json) for sources.
