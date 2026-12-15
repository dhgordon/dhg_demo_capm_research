# Evidence 02 — Model-written text: prompts and planted passages

- **Model:** `databricks-claude-opus-5-5` (D-015). **Prompts:** `src/data/prompts.py` (system prompt, transcript, summary and news prompts, and the required content per planted signal).
- The text was written in the run before the D-035 layout change and moved into `_cache/`, then into the new layout, with 0 new model calls. It has already passed the name, speaker and planted-fact checks.

## ZDRV 2026Q3 — header and the sentences that carry the planted facts
```
TICKER: ZDRV
ISSUER: Dravmont Semiconductor (synthetic)
QUARTER: 2026Q3
CALL_DATE: 2026-10-29
TYPE: full
 Revenue was $1,840 million and diluted earnings per share were $0.62.
Chief Executive Officer: The primary driver was an inventory correction across several of our core end markets.
 Based on our conversations with customers and the sell-through data available to us, we see this primarily as an inventory correction, not a loss of design wins or market position.
 Diluted EPS was $0.62.
```

## ZFNW 2026Q3 — header and the sentences that carry the planted facts
```
TICKER: ZFNW
ISSUER: Fenwarrow Bank (synthetic)
QUARTER: 2026Q3
CALL_DATE: 2026-10-29
TYPE: full
 Our provision for credit losses rose to $47 million from $18 million in the prior quarter, and our net charge-off ratio rose to 0.78% from 0.
Chief Executive Officer: Nearly all of that deterioration came from one place: our commercial real estate office exposure.
 Outside of office, our commercial real estate book, including multifamily, industrial and retail, continues to perform in line with our expectations.
 We have expanded our office portfolio review to cover every loan regardless of size, accelerated reappraisals on upcoming maturities, and tightened underwriting standards for new commercial real estate originations.
```

## ZPRV 2026Q3 — header and the sentences that carry the planted facts
```
TICKER: ZPRV
ISSUER: Pruvelle Beauty (synthetic)
QUARTER: 2026Q3
CALL_DATE: 2026-10-29
TYPE: full
 Even so, slowing comparable sales heading into the holiday season is not where we wanted to be, and we are planning the business with that in mind.
Chief Executive Officer: The other item I want to address up front is inventory, which ended the quarter up 22% from a year earlier.
9 million, with comparable sales growth of 1.
Chief Financial Officer: On the balance sheet, inventory was up 22% versus the prior year.
```

## Text checks from the generator run (RUN_SUMMARY)
```json
{
 "text": {
  "model_calls": 0,
  "retries": 0,
  "reused": 60,
  "migrated_from_old_layout": 60
 },
 "text_checks": {
  "no_real_names": true,
  "flagged": [],
  "unknown_speakers": [],
  "planted_facts_in_text": {
   "ZDRV": true,
   "ZFNW": true,
   "ZPRV": true
  }
 },
 "all_text_checks_pass": true
}
```
