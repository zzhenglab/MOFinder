# Process-detail distributions

The plotting script reads the cleaned process-detail CSVs and never changes either source table. Run from the repository root:

```powershell
python tools/plot_process_details.py --output results/process_details/figures --report-dir results/process_details/reports
```

`--output` receives three PNG figures; `--report-dir` receives local calculation tables and reports. Custom source paths can be supplied with `--positive` and `--negative`. Published PNGs appear in the [figure gallery](README.md#figures).

The figures describe all 15,340 cleaned positive tabular records from 4,568 DOIs, before model-training exclusions. Negative records are not plotted. The three outputs are:

- `process_enrich_vessel_type.png`: final vessel categories and counts.
- `process_enrich_vessel_volume.png`: accepted vessel capacities in mL on logarithmic axes with shared bins.
- `process_enrich_agitation.png`: final agitation categories and counts.

Panel **a** counts synthesis records. Panel **b** counts unique DOIs. Dashed lines mark mean capacities.

## Category preparation

The figures use the [process-detail table categories](../../data/processed_data/with_process_details/README.md). Vessel types with fewer than ten positive records are grouped under **Not reported** along with missing or unresolved types. For agitation, **No stirring** requires evidence of static or unstirred conditions.

The [source reviews](../../src/mofinder/curation/agitation_source_reviews.py) cover selected ambiguous descriptions. See the [classification rules](../../src/mofinder/curation/process_stirring.py) for details.

## Counting and provenance

Categorical panels include every positive record, including **Not reported**. DOI counts use one count per distinct DOI/category. A paper can contribute to multiple categories, so the sum of DOI-category counts may exceed the number of unique papers. DOI normalization removes URL or `doi:` prefixes, ignores case, and excludes blank DOIs from DOI summaries.

Capacity histograms use only positive finite numerical capacities. **Not reported** and **Ambiguous** capacities are excluded without imputation. Panel b uses one median accepted capacity per DOI; its dashed line is the arithmetic mean of those DOI medians. Histogram totals are checked to include every accepted value, including the upper tail.

The CSV tables give counts and coverage. In `distribution_summary.json`, `resolved_records` counts final categories after pooling rare vessel types.

Negative process annotations may be inherited from successful parent protocols, so this control does not constitute independent experimental verification of failed-trial process conditions.
