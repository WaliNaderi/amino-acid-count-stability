Online Resource 1 | Version 7 | 19 December 2026
Decision Stability in Amino Acid Count Extraction from Regulatory Drug Labels
Sayed Wali Naderi | Kazan National Research Technological University, Kazan, Russian Federation

Use a fresh extracted copy with Python 3.12 and assertions enabled. Check integrity before regenerating anything.
sha256sum -c SHA256SUMS
python check6.py
(cd historical && python verify.py | diff expected.txt - && python verify_intake.py)
(cd conversion && python check.py | diff expected.txt -)
python analysis.py
python architecture.py
python audit7.py

The first three Python checks require only the standard library. The analysis and plotting steps use SciPy and Matplotlib (see environment.txt). Compare regenerated CSV values. Font and plotting versions can change PNG bytes. Keep IDs as strings. Empty model output means abstention. Blank Target means provisional abstention. A missing PDF is a source status, never a reference decision.

S1_methods.csv describes the seven selectors. joined.csv and scores.csv are the inputs for the comparison. metrics.csv has percent values. multi.csv counts documents with competing numbers. pairs.csv compares outputs without references. consensus.csv identifies unanimous disagreements with provisional readings. candidate.csv treats each value independently before the document gate. risk.csv uses fractions and strict score cutoffs on previously accepted answers. Stored LR/SVM margins are rounded to six decimals. Original standalone outputs used unrounded scores. Qwen has no continuous score. For the exploratory prompt control see prompts.txt, direct6.py and direct6.json. The latter preserves both orders, raw normalized choices and resulting predictions. Local neural inference requires the checkpoint and withheld contexts. No human adjudication is implied.

Figures 1, 3, 4 and 5 use architecture.py and analysis.py. Figure 2 can be checked against K in joined.csv. Figures 6 and 7 correspond to conversion/figures.py Figure2 and Figure1 respectively (check the plotted axes). The conversion directory has recorded traces for 63 Canadian files, an inventory and Australian version records. It omits third-party documents. historical/ contains earlier five-method records, intake and scripts. Its title, README, numbering, historical plot, commands and older checksums refer to the earlier analysis. Updated *_by_id.py adapters preserve the original training aliases by identifier. Some historical scripts require restricted inputs. No downloadable weights, training text or full source replay is implied by these checks.

References.csv (lowercase filename) records bibliographic lookups, including fallback searches where direct resolution failed. These entries do not certify every claim or guarantee future access. The 17 supplemental entries are a feasibility roster. They have no model outcomes in this comparison.

Version 7. Start with MAP7.txt. audit7.py uses SciPy and the saved inference results. The seven named methods retain the same 106 inputs. The mean-pooling, checkpoint, letter-choice and restored-input runs are retrospective sensitivity checks only. The six rule and unit examples in units7.csv include provisional interpretations and are unsuitable for blinded review. review_template.csv is blank. No reader outcomes, model weights, training text or third-party PDF files are in this supplement. Check permissions, author identity and venue policy before deposit. No DOI has been minted.
