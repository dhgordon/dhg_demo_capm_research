# Evidence 08 — Genie agent (space) benchmarks

- **Space:** "Research Coverage (synthetic)", ID `01f1f8c251c715b89bab9f245aeba27d`. The definition is exported to `src/genie/space.json` and is reproducible with `tools/genie_build_and_test.py build`.
- **Tables (governed gold only):** `research.gold_coverage_results` (sector row filter, masks on unpublished fields) and `research.v_update_status` (a governed view applying the same policy functions). There are no bronze, silver or ungoverned gold tables.
- **Configured:** business column descriptions and synonyms; the technical column `last_change_at` excluded; 1 join (ticker and fiscal_quarter); text instructions (purpose, units, definitions of miss, beat, in line and late, how to rank, what not to answer, rounding); 4 example SQL pairs for the tricky patterns; 15 benchmarks; 5 starter questions.
- **Ground truth:** `src/genie/benchmarks.py` holds the SQL, and `src/genie/ground_truth.json` the results, run as persona P1.
- **Test:** each benchmark asked through the Conversation API (start-conversation, poll get-message, read the query result) as persona P1. Round 1 started 2026-12-15T20:01:42Z; the final round started 2026-12-15T20:07:32Z. **Match** means the same number of rows, and every expected row's values appear in one of Genie's rows (numbers compared at 2 decimals).
- **Time-dependent answers:** Q12 and Q13 depend on review activity. 4 reviews were approved for the test. Q13 (late) has no rows until 24 hours after the drafts were ready.

## Final round: 15 of 15 match

| # | Question | Expected result | Genie's answer | Match |
|---|---|---|---|---|
| Q1 | Which issuers missed EPS consensus by more than 5% in 2026Q3? | ZFNW · Fenwarrow Bank · -16.4<br>ZDRV · Dravmont Semiconductor · -12.7 | ZFNW · Fenwarrow Bank · -16.4<br>ZDRV · Dravmont Semiconductor · -12.7 | ✅ |
| Q2 | What are the top 3 issuers by attention score this quarter, and why? | ZDRV · Dravmont Semiconductor · 29.9 · EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q<br>ZFNW · Fenwarrow Bank · 28.0 · EPS miss 16.4%; credit provisions +161.1% q/q<br>ZPRV · Pruvelle Beauty · 16.5 · EPS beat 10.0%; inventory +22.0% y/y | ZDRV · Dravmont Semiconductor · 2026Q3 · 29.9 · EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q · 1<br>ZFNW · Fenwarrow Bank · 2026Q3 · 28.0 · EPS miss 16.4%; credit provisions +161.1% q/q · 2<br>ZPRV · Pruvelle Beauty · 2026Q3 · 16.5 · EPS beat 10.0%; inventory +22.0% y/y · 3 | ✅ |
| Q3 | How many issuers beat, were in line with, or missed EPS consensus in 2026Q3? | beat · 1<br>in line · 12<br>miss · 2 | beat · 1<br>in line · 12<br>miss · 2 | ✅ |
| Q4 | What was the average EPS surprise by sector in 2026Q3? | Regional banks · -3.3<br>Semiconductors · -2.0<br>Specialty retail · 1.8 | Regional banks · -3.3<br>Semiconductors · -2.0<br>Specialty retail · 1.8 | ✅ |
| Q5 | Which issuers guided next-quarter revenue below consensus in 2026Q3, and by how much? | ZDRV · Dravmont Semiconductor · -8.0<br>ZDRS · Drossmere Bancshares · -1.4<br>ZCRW · Carrowmede Bancorp · -1.3<br>ZMRF · Marlowfen Outfitters · -1.3<br>ZTSR · Tessaroy Systems · -1.3<br>ZYRW · Yarrowcleft Outdoor · -1.3<br>…(+6) | ZDRV · Dravmont Semiconductor · -8.0<br>ZDRS · Drossmere Bancshares · -1.4<br>ZCRW · Carrowmede Bancorp · -1.3<br>ZMRF · Marlowfen Outfitters · -1.3<br>ZTSR · Tessaroy Systems · -1.3<br>ZYRW · Yarrowcleft Outdoor · -1.3<br>…(+6) | ✅ |
| Q6 | How has Dravmont's EPS compared with consensus over the last 8 quarters? | 2024Q4 · 0.70 · 0.69 · 1.4<br>2025Q1 · 0.72 · 0.72 · 0.0<br>2025Q2 · 0.74 · 0.73 · 1.4<br>2025Q3 · 0.75 · 0.74 · 1.4<br>2025Q4 · 0.73 · 0.72 · 1.4<br>2026Q1 · 0.74 · 0.75 · -1.3<br>…(+2) | ZDRV · Dravmont Semiconductor · 2024Q4 · 2025-02-06 · 0.70 · 0.69 · 1.4 · in line<br>ZDRV · Dravmont Semiconductor · 2025Q1 · 2025-05-05 · 0.72 · 0.72 · 0.0 · in line<br>ZDRV · Dravmont Semiconductor · 2025Q2 · 2025-07-24 · 0.74 · 0.73 · 1.4 · in line<br>ZDRV · Dravmont Semiconductor · 2025Q3 · 2025-11-04 · 0.75 · 0.74 · 1.4 · in line<br>ZDRV · Dravmont Semiconductor · 2025Q4 · 2026-01-21 · 0.73 · 0.72 · 1.4 · in line<br>ZDRV · Dravmont Semiconductor · 2026Q1 · 2026-04-29 · 0.74 · 0.75 · -1.3 · in line<br>…(+2) | ✅ |
| Q7 | How did the average revenue surprise in Semiconductors compare with Regional banks in 2026Q2 and 2026Q3? | Regional banks · 2026Q2 · -0.4<br>Regional banks · 2026Q3 · -0.2<br>Semiconductors · 2026Q2 · 0.4<br>Semiconductors · 2026Q3 · -1.4 | 2026Q2 · Regional banks · -0.4<br>2026Q2 · Semiconductors · 0.4<br>2026Q3 · Regional banks · -0.2<br>2026Q3 · Semiconductors · -1.4 | ✅ |
| Q8 | Which 3 issuers' EPS surprise worsened most from 2026Q2 to 2026Q3? | ZFNW · 0.7 · -16.4 · -17.1<br>ZDRV · -1.3 · -12.7 · -11.4<br>ZOSW · 1.5 · 0.0 · -1.5 | ZFNW · Fenwarrow Bank · 0.7 · -16.4 · -17.1<br>ZDRV · Dravmont Semiconductor · -1.3 · -12.7 · -11.4<br>ZOSW · Ostrewick Financial · 1.5 · 0.0 · -1.5 | ✅ |
| Q9 | For Specialty retail, show each issuer's EPS and revenue versus consensus in 2026Q3 | ZMRF · Marlowfen Outfitters · 1.31 · 1.31 · 0.0 · 1385.0 · 1395.6 · -0.8<br>ZPRV · Pruvelle Beauty · 0.88 · 0.80 · 10.0 · 1863.0 · 1853.8 · 0.5<br>ZQRL · Quorlane Apparel · 0.89 · 0.90 · -1.1 · 779.5 · 771.9 · 1.0<br>ZTBC · Tibbercraft Home · 0.72 · 0.72 · 0.0 · 1512.4 · 1519.5 · -0.5<br>ZYRW · Yarrowcleft Outdoor · 1.19 · 1.19 · 0.0 · 1851.9 · 1863.1 · -0.6 | ZMRF · Marlowfen Outfitters · 1.31 · 1.31 · 0.0 · 1385.0 · 1395.6 · -0.8<br>ZPRV · Pruvelle Beauty · 0.88 · 0.80 · 10.0 · 1863.0 · 1853.8 · 0.5<br>ZQRL · Quorlane Apparel · 0.89 · 0.90 · -1.1 · 779.5 · 771.9 · 1.0<br>ZTBC · Tibbercraft Home · 0.72 · 0.72 · 0.0 · 1512.4 · 1519.5 · -0.5<br>ZYRW · Yarrowcleft Outdoor · 1.19 · 1.19 · 0.0 · 1851.9 · 1863.1 · -0.6 | ✅ |
| Q10 | How many 2026Q3 issuer updates are in each review status? | approved · 4<br>in_review · 1<br>new · 10 | approved · 4<br>in_review · 1<br>new · 10 | ✅ |
| Q11 | Which issuers that missed EPS consensus in 2026Q3 don't have an approved update yet? | ZFNW · Fenwarrow Bank · -16.4 · in_review | ZFNW · Fenwarrow Bank · -16.4 · in_review | ✅ |
| Q12 | What is the median review time from draft ready to approval for 2026Q3 updates? | 30.0 · 4 | 30.0 · 4 | ✅ |
| Q13 | Which 2026Q3 updates are late? | (no rows) | (no rows) | ✅ |
| Q14 | Which issuers are missing reported results for any of the last 8 quarters? | ZTSR · Tessaroy Systems · 2026Q2 | ZTSR · Tessaroy Systems · 2026Q2 | ✅ |
| Q15 | Which issuers' earnings calls were flagged cautious or negative in 2026Q3? | ZDRV · Dravmont Semiconductor · negative<br>ZFNW · Fenwarrow Bank · cautious<br>ZPRV · Pruvelle Beauty · cautious<br>ZQRL · Quorlane Apparel · cautious | ZFNW · Fenwarrow Bank · cautious · in_review · 2026-10-29<br>ZPRV · Pruvelle Beauty · cautious · approved · 2026-10-29<br>ZQRL · Quorlane Apparel · cautious · new · 2026-11-06<br>ZDRV · Dravmont Semiconductor · negative · approved · 2026-10-29 | ✅ |

## Iteration history

| Round | Matches | Mismatches | Fix |
|---|---|---|---|
| 1 | 13 / 15 | Q4, Q7: same rows and logic, but Genie returned unrounded averages (for example -3.34 vs -3.3; 0.425 vs 0.4) | Added a text instruction: round averages and percentages with round(x, 1). The comparison was **not** loosened |
| Retest Q4, Q7 | 2 / 2 | — | — |
| Final (all 15 again, after the instruction change) | 15 / 15 | — | — |

Round 1 mismatches as returned:

- **Q4** expected `[['Regional banks', '-3.3'], ['Semiconductors', '-2.0'], ['Specialty retail', '1.8']]`; Genie `[['Specialty retail', '1.78'], ['Semiconductors', '-1.9799999999999998'], ['Regional banks', '-3.34']]`
  - Genie SQL: `SELECT `sector`, AVG(`eps_surprise_pct`) AS `avg_eps_surprise_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `fiscal_quarter` = '2026Q3'   AND `sector` IS NOT NULL GROUP BY `sector` ORDER BY `avg_eps_surprise_pct` DESC`
- **Q7** expected `[['Regional banks', '2026Q2', '-0.4'], ['Regional banks', '2026Q3', '-0.2'], ['Semiconductors', '2026Q2', '0.4'], ['Semiconductors', '2026Q3', '-1.4']]`; Genie `[['2026Q2', 'Regional banks', '-0.3800000000000001'], ['2026Q2', 'Semiconductors', '0.42500000000000004'], ['2026Q3', 'Regional banks', '-0.18'], ['2026Q3', 'Semiconductors', '-1.4']]`
  - Genie SQL: `SELECT `fiscal_quarter`, `sector`, AVG(`revenue_surprise_pct`) AS `avg_revenue_surprise_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `sector` IN ('Semiconductors', 'Regional banks')   AND `fiscal_quarter` IN ('2026Q2', '2026Q3')   AND `sector` IS NOT NULL   AND `fiscal_quarter` IS NOT NULL GROUP BY `fiscal_quarter`, `sector` ORDER BY `fiscal_quarter`, `sector``

## Genie's SQL, final round

**Q1.** Which issuers missed EPS consensus by more than 5% in 2026Q3?
```sql
SELECT `ticker`, `issuer_name`, `eps_surprise_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `fiscal_quarter` = '2026Q3' AND `eps_surprise_pct` < -5 AND `ticker` IS NOT NULL AND `issuer_name` IS NOT NULL AND `eps_surprise_pct` IS NOT NULL ORDER BY `eps_surprise_pct` ASC
```

**Q2.** What are the top 3 issuers by attention score this quarter, and why?
```sql
WITH `latest_q` AS (
  SELECT MAX(`fiscal_quarter`) AS `fiscal_quarter`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` IS NOT NULL
), `ranked` AS (
  SELECT
    `ticker`,
    `issuer_name`,
    `fiscal_quarter`,
    `rule_score`,
    `score_reasons`,
    RANK() OVER (ORDER BY `rule_score` DESC, `ticker` ASC) AS `attention_rank`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` = (SELECT `fiscal_quarter` FROM `latest_q`)
    AND `rule_score` IS NOT NULL
    AND `ticker` IS NOT NULL
)
SELECT
  `ticker`,
  `issuer_name`,
  `fiscal_quarter`,
  `rule_score`,
  `score_reasons`,
  `attention_rank`
FROM `ranked`
WHERE `attention_rank` <= 3
ORDER BY `attention_rank` ASC, `rule_score` DESC, `ticker` ASC
```

**Q3.** How many issuers beat, were in line with, or missed EPS consensus in 2026Q3?
```sql
SELECT CASE WHEN `eps_surprise_pct` > 3 THEN 'beat' WHEN `eps_surprise_pct` < -3 THEN 'miss' ELSE 'in line' END AS `outcome`, count(*) AS `issuers` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `fiscal_quarter` = '2026Q3' GROUP BY 1 ORDER BY 1
```

**Q4.** What was the average EPS surprise by sector in 2026Q3?
```sql
SELECT `sector`, round(avg(`eps_surprise_pct`), 1) AS `avg_eps_surprise_pct`
FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
WHERE `fiscal_quarter` = '2026Q3'
  AND `sector` IS NOT NULL
  AND `eps_surprise_pct` IS NOT NULL
GROUP BY `sector`
ORDER BY `sector`
```

**Q5.** Which issuers guided next-quarter revenue below consensus in 2026Q3, and by how much?
```sql
SELECT `ticker`, `issuer_name`, `guidance_gap_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `fiscal_quarter` = '2026Q3' AND `guidance_gap_pct` IS NOT NULL AND `guidance_gap_pct` < 0 ORDER BY `guidance_gap_pct` ASC, `ticker` ASC
```

**Q6.** How has Dravmont's EPS compared with consensus over the last 8 quarters?
```sql
SELECT `ticker`, `issuer_name`, `fiscal_quarter`, `report_date`, `eps_diluted`, `consensus_eps`, `eps_surprise_pct`, CASE WHEN `eps_surprise_pct` > 3 THEN 'beat' WHEN `eps_surprise_pct` < -3 THEN 'miss' ELSE 'in line' END AS `eps_vs_consensus` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE lower(`issuer_name`) LIKE '%dravmont%' OR lower(`ticker`) = 'dravmont' ORDER BY `fiscal_quarter`
```

**Q7.** How did the average revenue surprise in Semiconductors compare with Regional banks in 2026Q2 and 2026Q3?
```sql
SELECT `fiscal_quarter`, `sector`, round(avg(`revenue_surprise_pct`), 1) AS `avg_revenue_surprise_pct`
FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
WHERE `sector` IN ('Semiconductors', 'Regional banks')
  AND `fiscal_quarter` IN ('2026Q2', '2026Q3')
  AND `sector` IS NOT NULL
  AND `fiscal_quarter` IS NOT NULL
GROUP BY `fiscal_quarter`, `sector`
ORDER BY `fiscal_quarter`, `sector`
```

**Q8.** Which 3 issuers' EPS surprise worsened most from 2026Q2 to 2026Q3?
```sql
WITH `issuer_changes` AS (
  SELECT
    `ticker`,
    `issuer_name`,
    MAX(CASE WHEN `fiscal_quarter` = '2026Q2' THEN `eps_surprise_pct` END) AS `eps_surprise_2026Q2_pct`,
    MAX(CASE WHEN `fiscal_quarter` = '2026Q3' THEN `eps_surprise_pct` END) AS `eps_surprise_2026Q3_pct`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` IN ('2026Q2', '2026Q3')
    AND `ticker` IS NOT NULL
    AND `issuer_name` IS NOT NULL
    AND `eps_surprise_pct` IS NOT NULL
  GROUP BY `ticker`, `issuer_name`
  HAVING MAX(CASE WHEN `fiscal_quarter` = '2026Q2' THEN `eps_surprise_pct` END) IS NOT NULL
     AND MAX(CASE WHEN `fiscal_quarter` = '2026Q3' THEN `eps_surprise_pct` END) IS NOT NULL
), `ranked` AS (
  SELECT
    `ticker`,
    `issuer_name`,
    `eps_surprise_2026Q2_pct`,
    `eps_surprise_2026Q3_pct`,
    ROUND(`eps_surprise_2026Q3_pct` - `eps_surprise_2026Q2_pct`, 1) AS `eps_surprise_change_pct`,
    RANK() OVER (ORDER BY (`eps_surprise_2026Q3_pct` - `eps_surprise_2026Q2_pct`) ASC) AS `worsened_rank`
  FROM `issuer_changes`
)
SELECT
  `ticker`,
  `issuer_name`,
  `eps_surprise_2026Q2_pct`,
  `eps_surprise_2026Q3_pct`,
  `eps_surprise_change_pct`
FROM `ranked`
WHERE `worsened_rank` <= 3
ORDER BY `worsened_rank`, `ticker`
```

**Q9.** For Specialty retail, show each issuer's EPS and revenue versus consensus in 2026Q3
```sql
SELECT `ticker`, `issuer_name`, `eps_diluted`, `consensus_eps`, `eps_surprise_pct`, `revenue_musd`, `consensus_revenue_musd`, `revenue_surprise_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `sector` = 'Specialty retail' AND `fiscal_quarter` = '2026Q3' AND `issuer_name` IS NOT NULL AND `ticker` IS NOT NULL ORDER BY `issuer_name`, `ticker`
```

**Q10.** How many 2026Q3 issuer updates are in each review status?
```sql
SELECT `status`, COUNT(*) AS `issuer_updates`
FROM `capm_research_copilot_catalog`.`research`.`v_update_status`
WHERE `fiscal_quarter` = '2026Q3'
  AND `status` IS NOT NULL
GROUP BY `status`
ORDER BY `status`
```

**Q11.** Which issuers that missed EPS consensus in 2026Q3 don't have an approved update yet?
```sql
SELECT `r`.`ticker`, `r`.`issuer_name`, `r`.`eps_surprise_pct`, `s`.`status`
FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` AS `r`
JOIN `capm_research_copilot_catalog`.`research`.`v_update_status` AS `s`
  ON `r`.`ticker` = `s`.`ticker` AND `r`.`fiscal_quarter` = `s`.`fiscal_quarter`
WHERE `r`.`fiscal_quarter` = '2026Q3'
  AND `r`.`eps_surprise_pct` < -3
  AND `s`.`status` <> 'approved'
ORDER BY `r`.`ticker`
```

**Q12.** What is the median review time from draft ready to approval for 2026Q3 updates?
```sql
SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY `review_minutes`) AS `median_review_minutes`, count(*) AS `approved_updates` FROM `capm_research_copilot_catalog`.`research`.`v_update_status` WHERE `fiscal_quarter` = '2026Q3' AND `status` = 'approved' AND `review_minutes` IS NOT NULL
```

**Q13.** Which 2026Q3 updates are late?
```sql
SELECT `ticker`, `issuer_name`, `sector`, `fiscal_quarter`, `report_date`, `status`, `owner_role`, `draft_ready_at`, `approved_at`, `review_minutes`, `is_late` FROM `capm_research_copilot_catalog`.`research`.`v_update_status` WHERE `fiscal_quarter` = '2026Q3' AND `is_late` = true ORDER BY `report_date`, `ticker`
```

**Q14.** Which issuers are missing reported results for any of the last 8 quarters?
```sql
WITH `q` AS (
  SELECT DISTINCT `fiscal_quarter`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
),
`i` AS (
  SELECT DISTINCT `ticker`, `issuer_name`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
)
SELECT
  `i`.`ticker`,
  `i`.`issuer_name`,
  `q`.`fiscal_quarter` AS `missing_quarter`
FROM `i`
CROSS JOIN `q`
LEFT JOIN `capm_research_copilot_catalog`.`research`.`gold_coverage_results` AS `r`
  ON `r`.`ticker` = `i`.`ticker`
 AND `r`.`fiscal_quarter` = `q`.`fiscal_quarter`
WHERE `r`.`ticker` IS NULL
ORDER BY `i`.`ticker`, `q`.`fiscal_quarter`
```

**Q15.** Which issuers' earnings calls were flagged cautious or negative in 2026Q3?
```sql
SELECT `ticker`, `issuer_name`, `tone`, `status`, `report_date` FROM `capm_research_copilot_catalog`.`research`.`v_update_status` WHERE `fiscal_quarter` = '2026Q3' AND `tone` IN ('cautious', 'negative') AND `tone` IS NOT NULL AND `ticker` IS NOT NULL ORDER BY `tone`, `ticker`
```

## Governance check: the same question as persona P3 (sales reader)

My entitlement row was switched to P3, Q2 was asked, then the row was restored to P1.

- **Status:** COMPLETED. **Rows returned:** `[['1', 'ZBRN', 'Brinnoway Savings', '2026Q3', '', 'RESTRICTED'], ['2', 'ZCRW', 'Carrowmede Bancorp', '2026Q3', '', 'RESTRICTED'], ['3', 'ZDRS', 'Drossmere Bancshares', '2026Q3', '', 'RESTRICTED']]`
- **Genie's text:** "For **2026Q3**, the 3 issuers shown are **Brinnoway Savings (ZBRN)**, **Carrowmede Bancorp (ZCRW)**, and **Drossmere Bancshares (ZDRS)**. Their **attention scores are not visible** and the reasons are marked **RESTRICTED**, so the data only supports identifying these three issuers as the returned top 3 for this quarter; across all 3 rows, the score and reason fields are restricted."

**Result:** the masks applied through Genie. Scores came back empty and reasons as RESTRICTED, and Genie said the scores are not visible.
**Finding (open):** it still listed 3 issuers in alphabetical order, because all scores are null. A reader could take that for a ranking. Proposed fix: an instruction that when rule_score is empty for all rows, Genie should say the ranking isn't available to this user and list no issuers.
