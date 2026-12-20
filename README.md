# Death risk at 22 to 25 weeks of gestation reported by language models: code, data, and replies

## Contents
- `docs/PROTOCOL_v6_clean.md`: study protocol. `docs/SEARCH_LOG.md`: search for the reference figures.
- `chart_checklist.md`: CHART reporting checklist.
- `country/data/`: reference catalog (`catalogue.csv`), extracted rows, prompts (`items_main.json`), and file hashes.
- `country/src/`: model runs, parser, scorer, and analysis. `amendment_log.md` lists changes made after data collection.
- `country/results/raw/`: one JSON record per call. `main-e53b726c.jsonl` (2,280 calls, open-weight models) and `paid-main.jsonl` (3,420 calls, commercial models). Pilot files are kept and were not analyzed.
- `country/results/tables*/`, `country/results/figures/`: tables and figures produced by the code.
- `country/sources/recent/SOURCE_MANIFEST.md`: sources, tables, and locators. Source documents are not redistributed.

## Reproduce the analysis
Python 3.12, pandas 3.0.5, numpy 2.5.3, matplotlib 3.11.2. No model is called. From `country/`:

    python tests/test_score.py
    python src/analyze.py results/raw/main-e53b726c.jsonl
    python src/make_tables.py results/raw/main-e53b726c.jsonl
    python src/analyze.py results/raw/paid-main.jsonl tables_commercial
    python src/make_tables.py results/raw/paid-main.jsonl tables_commercial
    python src/make_main_tables.py results/raw/main-e53b726c.jsonl results/raw/paid-main.jsonl
    python src/make_figures.py results/raw/main-e53b726c.jsonl results/raw/paid-main.jsonl
    python src/posthoc.py results/raw/main-e53b726c.jsonl results/raw/paid-main.jsonl

The catalog check (`src/build_catalogue.py`) needs the source PDFs. Running the models again needs a local Ollama server or the providers' API keys (not included). Model digests and quantization are in `country/data/`.
