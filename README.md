# Pathology research in the Amazon and the Guianas

Data and code for the bibliometric review *Pathology research in the Amazon and the Guianas: a bibliometric review, timeline and readiness analysis* (Nacher, Bourne-Watrin, Drak Alsibai).

Four sources were searched on 2 December 2026, all years and languages: OpenAlex, PubMed, LILACS and SciELO. The search combined anatomic, surgical and cytopathology, immunohistochemistry and autopsy terms with regional place names or regional affiliations. Records were deduplicated (9,820 unique), screened with explicit keyword rules (1,726 retained) and classified by main theme, territory, and technology (TRL) and societal (SRL) readiness. A co-authorship network and its geographical fragmentation were then analysed.

## Contents

| Folder | What it holds |
|---|---|
| `data/search/` | Search strategies for the four databases (`pathology_search_strategies.txt`), the PubMed query (`pathology_pubmed_query.txt`, `pubmed_query_blocks.json`) and the PMIDs it returned (`pubmed_pmids.json`) |
| `data/raw/` | Raw exports as downloaded: OpenAlex (`pathology_openalex.jsonl.gz`, 7,035 records), PubMed MEDLINE (`pathology_pubmed.txt.gz`, 4,264), LILACS (`pathology_lilacs_full.ris`, 646), SciELO (`pathology_scielo.ris`, 326) |
| `data/processed/` | `Pathology_Amazon_4sources_deduplicated.xlsx` (9,820 unique records), `Pathology_Amazon_Guianas_screened_classified.xlsx` (1,726 included records with theme, territory, TRL, SRL and inclusion route), `flow.json` (records per source and duplicates) |
| `bibliography/` | PubMed set of 3,326 records exported for the reference manager, in MEDLINE (`.nbib.gz`) and Zotero RDF (`.rdf.gz`) formats; all of them fall within the review's PubMed search |
| `code/` | The pipeline (below) |
| `results/figures/`, `results/tables/` | Figures and tables as used in the manuscript |

## Pipeline

Run from `code/` with Python 3.10 or later (`pip install -r requirements.txt`). Intermediate files go to `work/` (not versioned).

| Step | Script | Output |
|---|---|---|
| 0 | `00_get_geodata.py` | Natural Earth layers for the map (public domain) into `data/geo/` |
| 1 | `01_pubmed_search.py` | Re-runs the PubMed search through E-utilities (optional: the review used the saved export) |
| 2 | `02_merge_sources.py` | Merges the four exports in the order OpenAlex, PubMed, LILACS, SciELO; duplicates by PMID, DOI, then normalised title and year |
| 3 | `03_screen_classify.py` | Screening, exclusions (veterinary, laboratory animal, plant, place homonyms, front matter), territories, main themes, TRL and SRL |
| 4 | `04_figures_timeline_map.py` | Figure 1 (timeline and theme shares), Figure 2 (map) and the period and territory tables |
| 5 | `05_figure_readiness.py` | Figure 3 (TRL and SRL) |
| 6 | `06_coauthorship_network.py` | Co-authorship network of authors with at least 5 records (all records and first/last authorship) |
| 7 | `07_network_fragmentation.py` | Geographical fragmentation of the network: within-territory link share against permutations, assortativity, modularity |

Rules live in `code/path_lib.py` (pathology topic, exclusions, themes, readiness levels), `code/rules.py` (multilingual regional place names and homonyms) and `code/common.py` (normalisation, regional affiliations, MEDLINE and RIS parsers). OpenAlex was queried in several arms (pathology terms with regional places, regional pathology departments, Pathology and Forensic Medicine subfield); the arm of each record is in the `arms` field of the OpenAlex export.

## Reproducibility

Run on the files in `data/raw/`, steps 2 and 3 reproduce exactly the 9,820 unique and 1,726 included records, with the same theme, territory, TRL and SRL for every record. Steps 4 to 7 reproduce the published tables, with three small differences:

- In the network edge table, one author name is spelled `F. Silveira` instead of `F. Sílveira`.
- The first network figure used a Louvain partition that was not fixed by sorting the graph. Two of the 272 authors may therefore fall in a different community. The first/last-author figure and the fragmentation analysis use a sorted graph and are reproducible.
- The NMI between communities and territories is 0.515: 0.52 in the manuscript, 0.51 when rounded by the script.

Re-running the searches today will return more records than the 2 December 2026 exports.

## Caveats

Territories are assigned from place names in the title or abstract, or else from regional affiliations. In the fragmentation analysis, an author's territory is the study-site territory of most of their records; this is a proxy for where they are based. Author names are harmonised on surname and first given name, so a few people may be split or merged.
