# Decision rules (blind second reading of drug labels)

## Task
For every row in documents.csv, read the label and decide what integer, if any, is the stated amino acid count of the active product.

## Blindness rules
- Use only this folder and the Source_URL of each row. Do not open parent folders or search for other files, earlier answers, the article or its repository.
- Do not use outside knowledge of protein sequences.

## Decision classes
- NUMBER: an exact integer that the label explicitly attributes to the active product or an allowed molecular unit.
- ABSTAIN: the evidence is insufficient, or several values remain plausible after reading all of it.
- UNRESOLVED: the file cannot be opened or downloaded, or the edition cannot be verified. Never treat this as ABSTAIN.

## Allowed (NUMBER) evidence
- The stated length of an identical repeating monomer (do not multiply by copies).
- An active fragment that the text identifies as the product.
- An explicit count for a single protein attached to a nonprotein carrier.

## Never allowed
- Never add the lengths of unlike chains.
- A linker, an approximate length, a residue position, a substitution or a different molecule cannot support an answer.

## Procedure
1. Convert PDFs with `pdftotext -layout`. Read the whole relevant text, not only the first search hit. Search for "amino", "residue" and "chain", and check the page itself when the text looks broken.
2. If Local_file is empty, download Source_URL. If that fails, record UNRESOLVED. Do not substitute another product or edition.
3. Process documents one at a time. Append each result to output/readings.csv before starting the next.
4. Do not write a script that assigns answers by pattern matching. Scripts may only convert files and locate passages.

## Output columns
ID, Decision (NUMBER, ABSTAIN or UNRESOLVED), Integer, Page, Quoted_passage (copied exactly), Molecule, Unit_type, Reason, Edition_date

At the end, write output/run_info.txt with the tool, model name and version, date, and number of documents in each decision class.
