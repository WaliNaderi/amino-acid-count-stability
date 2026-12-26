# Second reading

AI reading, not human adjudication. The documents were re-read by AI models given only the labels or their source links and the decision rules.

## Correction note: multiple models
The earlier OpenCode session "Apply INSTRUCTIONS.md to 106 documents" began with model `deepseek-v4.1-flash-free` and was later switched to `nemotron-3.5-super-vl-free` after deepseek was interrupted ("Step interrupted"). Per `second_reading/audit.md`, deepseek confirmedly wrote rows `00018659` and `00053202` before the switch; `nemotron-3.5-super-vl-free` wrote all rows with timestamps after the switch. The exact split for the remaining rows could not be verified from the available session logs. `run_info.txt` records `nemotron-3.5-super-vl-free` as the model because it completed the session.

- 106 records processed; 6 Australian records unavailable (AU19, AU25, AU37, AU38, AU41, AU48 recorded as UNRESOLVED).
- Against the second reading, NoML and Hybrid each matched 57 of 63 Canadian records, and 31 and 30 of 37 Australian records, respectively.
- AU195 and AU200 abstentions appear to be reader misses, so the claim in run_info.txt of full-text reading is not reliable.
- This is not human adjudication, and both models may share errors.

Contents:
- `readings.csv`: second-reading decisions for all 106 records (columns: ID, Decision, Integer, Page, Quoted_passage, Molecule, Unit_type, Reason, Edition_date).
- `run_info.txt`: tooling, model, date, and decision-class counts for the second reading.
- `decision-rules.md`: the blindness and decision rules applied.
- `audit.md`: audit of the earlier OpenCode session "Apply INSTRUCTIONS.md to 106 documents".
