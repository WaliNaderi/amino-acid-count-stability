# Decision stability in amino acid count extraction from regulatory drug labels

Data and code for the article by Sayed Wali Naderi.

## Contents
- `ESM/`: candidate scores, outputs of seven selectors, conversion records and analysis scripts. Start with `ESM/README.txt`.
- `search_queries/`: logged discovery queries and returned links.
- `second_reading/`: second (AI) reading of all 106 documents; see `second_reading/README.md`.
- `verify_revision.py`: recomputes agreement, F1 and the paired comparisons.

## Contributions
Sayed Wali Naderi was responsible for conceiving the research, searching for documents, making the design decisions, writing the initial code, running some of the tests, analysis and related work. AI tools served as assistants: ChatGPT (searching, screening, provisional readings, code completion and debugging, analysis, drafting, translation and source checks), and DeepSeek and Nemotron (second reading).

## Licences
- Code: MIT (see `LICENSE`).
- Author's own data and annotations: CC BY 4.0 (see `LICENSE-DATA.md`). Quoted label passages, third-party documents and third-party models are excluded and keep their own terms.

## Folder structure
- `ESM/`: candidate scores, outputs of seven selectors, conversion records and analysis scripts. Start with `ESM/README.txt`.
- `search_queries/`: logged discovery queries and returned links.
- `second_reading/`: second (AI) reading of all 106 documents; see `second_reading/README.md`. Contains `readings.csv`, `run_info.txt`, `decision-rules.md` and `audit.md`. No PDFs, no full label texts, no compare file, no private data.
- `verify_revision.py`: recomputes agreement, F1 and the paired comparisons.

## Run (Windows)

### 1. Install dependencies
Create and activate a local virtual environment, then install the core packages:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Optional: install the heavier ESM exploratory-inference dependencies only if you
need the SciBERT/Qwen checkpoint-based checks:

    pip install -r requirements-esm.txt

### 2. Download label PDFs (optional, solves the source-replay limitation)
The repository does not include third-party label PDFs. To replay the source
documents locally, ensure the `source_url` column of `data_manifest.csv` contains
the public regulatory URL for each drug (populated for all 106 records from the
archived source list), then run:

    python download_labels.py

PDFs are saved to `data/raw_pdfs/` (gitignored). Failed downloads are logged to
`download_log.csv`. The downloader sends a standard browser User-Agent header
and retries with backoff.

Download behavior by source:
- Canadian labels (`pdf.hres.ca`): download cleanly and reliably.
- Australian labels (`tga.gov.au`, `medsinfo.com.au`, `apps.medicines.org.au`):
  may block or time out on automated bulk requests. These are expected
  failures — six AU records (AU19, AU25, AU37, AU38, AU41, AU48) were already
  recorded as UNRESOLVED in the original reading because their source files
  were unavailable.

Currently 64 label PDFs are available locally in `data/raw_pdfs/`: the 63
Canadian labels plus `AU185.pdf` (abaloparatide / Eladynos), recovered from the
archived project files. The remaining 42 Australian label PDFs can be opened in
a browser with `open_missing_urls.bat`.

### 3. Run the full pipeline
Run the end-to-end analysis from the repository root:

    python run_pipeline.py

This executes `verify_revision.py` (agreement and paired comparisons) and
`ESM/analysis.py` (per-method metrics and figures), then writes `Contrasts.csv`
and the PNG figures under `ESM/`.

Equivalent single step:

    python verify_revision.py

### 4. Create a human-audit sheet (all 106 records)
Generate a full-coverage audit sheet for independent human verification of every
drug label:

    python audit_sample.py [--seed 42] [--size 106]

This writes `human_audit_sheet.csv` with all 106 records from `data_manifest.csv`,
including `source_url` so blocked Australian PDFs can be opened directly in a
Windows browser. Columns for `ai_reading`, `ai_integer` are pre-filled from the
second AI reading; fill in `human_verified_reading`, `is_correct`, and `notes`
manually to document independent human adjudication.

Use `--size <n>` for a smaller stratified sample (e.g., `--size 25`).

### 5. Evaluate the completed human audit (automated statistics)
Once `human_audit_sheet.csv` is filled in, run:

    python evaluate_audit.py

This writes `audit_summary.txt` with publication-ready metrics:
  - Overall accuracy (%) with 95% Wilson score confidence interval
  - Precision, recall, and F1 (NUMBER = positive; ABSTAIN/UNRESOLVED = negative)
  - True/false positive/negative counts
  - Per-site (CA / AU) accuracy breakdown

Confidence intervals use the Wilson score method via `scipy.stats.proportion_confint`.

## Dataset status
- `data_manifest.csv`: 106 drug records (63 CA, 43 AU), all with a public
  `source_url`. Australian URLs follow the archived `ESM/conversion/sources.csv`.
- 6 AU records are UNRESOLVED (AU19, AU25, AU37, AU38, AU41, AU48): their
  source files returned 403 Forbidden or connection refused at download time.
- PDFs are not stored in the repository (gitignored). 64 label PDFs are present
  locally in `data/raw_pdfs/` (63 CA + `AU185.pdf`); run `download_labels.py` to
  fetch them, or `open_missing_urls.bat` for the 42 remaining AU URLs.

## Limits
Reference readings are provisional, prepared with AI assistance, and have no independent human adjudication. Third-party label PDFs are not hosted in this repository due to copyright; they remain the property of their respective regulatory authorities. Users can reproduce the source dataset locally using `data_manifest.csv` and `download_labels.py`, then run the full analysis via `run_pipeline.py`.

## Use
Third-party documents and models keep their own terms. Not for clinical use.
