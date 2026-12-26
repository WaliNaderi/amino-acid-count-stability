# Decision stability in amino acid count extraction from regulatory drug labels

Data and code for the article by Sayed Wali Naderi.

## Contents
- `ESM/`: candidate scores, outputs of seven selectors, conversion records and analysis scripts. Start with `ESM/README.txt`.
- `search_queries/`: logged discovery queries and returned links.
- `second_reading/`: second (AI) reading of all 106 documents; see `second_reading/README.md`.
- `verify_revision.py`: recomputes agreement, F1 and the paired comparisons.

## Licences
- Code: MIT (see `LICENSE`).
- Author's own data and annotations: CC BY 4.0 (see `LICENSE-DATA.md`). Quoted label passages, third-party documents and third-party models are excluded and keep their own terms.

## Folder structure
- `ESM/`: candidate scores, outputs of seven selectors, conversion records and analysis scripts. Start with `ESM/README.txt`.
- `search_queries/`: logged discovery queries and returned links.
- `second_reading/`: second (AI) reading of all 106 documents; see `second_reading/README.md`. Contains `readings.csv`, `run_info.txt`, `decision-rules.md` and `audit.md`. No PDFs, no full label texts, no compare file, no private data.
- `verify_revision.py`: recomputes agreement, F1 and the paired comparisons.

## Run
Python 3.12 with SciPy:

    python verify_revision.py

## Limits
Reference readings are provisional, prepared with AI assistance, and have no independent human adjudication. The repository does not include third-party label PDFs, training texts or model weights, so it does not support retraining or full source replay.

## Use
Third-party documents and models keep their own terms. Not for clinical use.
