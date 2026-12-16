# Evidence 08 — Genie benchmark comparison

Generated 2026-12-16 01:08:32 UTC by tools/generate_evidence.py from the live workspace.

Proves the Genie agent answers correctly. For each benchmark question, the ground-truth SQL is run now, the same question is asked through the Genie Conversation API now, and the values are compared. A match means the same number of rows, with every expected row's values present in one of Genie's rows.

**15 of 15 match.** Asked as the caller (persona P1).

| # | Question | Expected (ground truth, now) | Genie (now) | Match |
|---|---|---|---|---|
| Q1 | Which issuers missed EPS consensus by more than 5% in 2026Q3? | ZFNW · Fenwarrow Bank · -16.4<br>ZDRV · Dravmont Semiconductor · -12.7 | ZFNW · Fenwarrow Bank · -16.4<br>ZDRV · Dravmont Semiconductor · -12.7 | ✅ |
| Q2 | What are the top 3 issuers by attention score this quarter, and why? | ZDRV · Dravmont Semiconductor · 29.9 · EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q<br>ZFNW · Fenwarrow Bank · 28.0 · EPS miss 16.4%; credit provisions +161.1% q/q<br>ZPRV · Pruvelle Beauty · 16.5 · EPS beat 10.0%; inventory +22.0% y/y | 1 · ZDRV · Dravmont Semiconductor · 29.9 · EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q<br>2 · ZFNW · Fenwarrow Bank · 28.0 · EPS miss 16.4%; credit provisions +161.1% q/q<br>3 · ZPRV · Pruvelle Beauty · 16.5 · EPS beat 10.0%; inventory +22.0% y/y | ✅ |
| Q3 | How many issuers beat, were in line with, or missed EPS consensus in 2026Q3? | beat · 1<br>in line · 12<br>miss · 2 | beat · 1<br>in line · 12<br>miss · 2 | ✅ |
| Q4 | What was the average EPS surprise by sector in 2026Q3? | Regional banks · -3.3<br>Semiconductors · -2.0<br>Specialty retail · 1.8 | Regional banks · -3.3<br>Semiconductors · -2.0<br>Specialty retail · 1.8 | ✅ |
| Q5 | Which issuers guided next-quarter revenue below consensus in 2026Q3, and by how much? | ZDRV · Dravmont Semiconductor · -8.0<br>ZDRS · Drossmere Bancshares · -1.4<br>ZCRW · Carrowmede Bancorp · -1.3<br>ZMRF · Marlowfen Outfitters · -1.3<br>ZTSR · Tessaroy Systems · -1.3<br>ZYRW · Yarrowcleft Outdoor · -1.3 | ZDRV · Dravmont Semiconductor · -8.0<br>ZDRS · Drossmere Bancshares · -1.4<br>ZCRW · Carrowmede Bancorp · -1.3<br>ZMRF · Marlowfen Outfitters · -1.3<br>ZTSR · Tessaroy Systems · -1.3<br>ZYRW · Yarrowcleft Outdoor · -1.3 | ✅ |
| Q6 | How has Dravmont's EPS compared with consensus over the last 8 quarters? | 2024Q4 · 0.70 · 0.69 · 1.4<br>2025Q1 · 0.72 · 0.72 · 0.0<br>2025Q2 · 0.74 · 0.73 · 1.4<br>2025Q3 · 0.75 · 0.74 · 1.4<br>2025Q4 · 0.73 · 0.72 · 1.4<br>2026Q1 · 0.74 · 0.75 · -1.3 | 2024Q4 · Dravmont Semiconductor · 0.70 · 0.69 · 1.4<br>2025Q1 · Dravmont Semiconductor · 0.72 · 0.72 · 0.0<br>2025Q2 · Dravmont Semiconductor · 0.74 · 0.73 · 1.4<br>2025Q3 · Dravmont Semiconductor · 0.75 · 0.74 · 1.4<br>2025Q4 · Dravmont Semiconductor · 0.73 · 0.72 · 1.4<br>2026Q1 · Dravmont Semiconductor · 0.74 · 0.75 · -1.3 | ✅ |
| Q7 | How did the average revenue surprise in Semiconductors compare with Regional banks in 2026Q2 and 2026Q3? | Regional banks · 2026Q2 · -0.4<br>Regional banks · 2026Q3 · -0.2<br>Semiconductors · 2026Q2 · 0.4<br>Semiconductors · 2026Q3 · -1.4 | 2026Q2 · Regional banks · -0.4 · 5<br>2026Q2 · Semiconductors · 0.4 · 4<br>2026Q3 · Regional banks · -0.2 · 5<br>2026Q3 · Semiconductors · -1.4 · 5 | ✅ |
| Q8 | Which 3 issuers' EPS surprise worsened most from 2026Q2 to 2026Q3? | ZFNW · 0.7 · -16.4 · -17.1<br>ZDRV · -1.3 · -12.7 · -11.4<br>ZOSW · 1.5 · 0.0 · -1.5 | ZFNW · Fenwarrow Bank · 0.7 · -16.4 · -17.1<br>ZDRV · Dravmont Semiconductor · -1.3 · -12.7 · -11.4<br>ZOSW · Ostrewick Financial · 1.5 · 0.0 · -1.5 | ✅ |
| Q9 | For Specialty retail, show each issuer's EPS and revenue versus consensus in 2026Q3 | ZMRF · Marlowfen Outfitters · 1.31 · 1.31 · 0.0 · 1385.0 · 1395.6 · -0.8<br>ZPRV · Pruvelle Beauty · 0.88 · 0.80 · 10.0 · 1863.0 · 1853.8 · 0.5<br>ZQRL · Quorlane Apparel · 0.89 · 0.90 · -1.1 · 779.5 · 771.9 · 1.0<br>ZTBC · Tibbercraft Home · 0.72 · 0.72 · 0.0 · 1512.4 · 1519.5 · -0.5<br>ZYRW · Yarrowcleft Outdoor · 1.19 · 1.19 · 0.0 · 1851.9 · 1863.1 · -0.6 | ZMRF · Marlowfen Outfitters · 1385.0 · 1395.6 · -0.8 · 1.31 · 1.31 · 0.0<br>ZPRV · Pruvelle Beauty · 1863.0 · 1853.8 · 0.5 · 0.88 · 0.80 · 10.0<br>ZQRL · Quorlane Apparel · 779.5 · 771.9 · 1.0 · 0.89 · 0.90 · -1.1<br>ZTBC · Tibbercraft Home · 1512.4 · 1519.5 · -0.5 · 0.72 · 0.72 · 0.0<br>ZYRW · Yarrowcleft Outdoor · 1851.9 · 1863.1 · -0.6 · 1.19 · 1.19 · 0.0 | ✅ |
| Q10 | How many 2026Q3 issuer updates are in each review status? | new · 15 | new · 15 | ✅ |
| Q11 | Which issuers that missed EPS consensus in 2026Q3 don't have an approved update yet? | ZDRV · Dravmont Semiconductor · -12.7 · new<br>ZFNW · Fenwarrow Bank · -16.4 · new | ZDRV · Dravmont Semiconductor · -12.7 · new<br>ZFNW · Fenwarrow Bank · -16.4 · new | ✅ |
| Q12 | What is the median review time from draft ready to approval for 2026Q3 updates? |  · 0 |  · 0 | ✅ |
| Q13 | Which 2026Q3 updates are late? | (no rows) | (no rows) | ✅ |
| Q14 | Which issuers are missing reported results for any of the last 8 quarters? | ZTSR · Tessaroy Systems · 2026Q2 | ZTSR · Tessaroy Systems · 2026Q2 | ✅ |
| Q15 | Which issuers' earnings calls were flagged cautious or negative in 2026Q3? | ZDRV · Dravmont Semiconductor · negative<br>ZFNW · Fenwarrow Bank · cautious<br>ZPRV · Pruvelle Beauty · cautious<br>ZQRL · Quorlane Apparel · cautious | ZFNW · Fenwarrow Bank · cautious · new · 2026-10-29<br>ZPRV · Pruvelle Beauty · cautious · new · 2026-10-29<br>ZQRL · Quorlane Apparel · cautious · new · 2026-11-06<br>ZDRV · Dravmont Semiconductor · negative · new · 2026-10-29 | ✅ |

## Genie's SQL

**Q1.** Which issuers missed EPS consensus by more than 5% in 2026Q3?
```sql
SELECT `ticker`, `issuer_name`, `eps_surprise_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `fiscal_quarter` = '2026Q3' AND `eps_surprise_pct` < -5 AND `ticker` IS NOT NULL AND `issuer_name` IS NOT NULL AND `eps_surprise_pct` IS NOT NULL ORDER BY `eps_surprise_pct` ASC
```

**Q2.** What are the top 3 issuers by attention score this quarter, and why?
```sql
WITH latest_q AS (
  SELECT MAX(`fiscal_quarter`) AS `fiscal_quarter`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` IS NOT NULL
), ranked AS (
  SELECT
    `ticker`,
    `issuer_name`,
    `rule_score`,
    `score_reasons`,
    RANK() OVER (ORDER BY `rule_score` DESC, `ticker` ASC) AS `attention_rank`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` = (SELECT `fiscal_quarter` FROM latest_q)
    AND `rule_score` IS NOT NULL
)
SELECT
  `attention_rank`,
  `ticker`,
  `issuer_name`,
  `rule_score`,
  `score_reasons`
FROM ranked
WHERE `attention_rank` <= 3
ORDER BY `attention_rank`, `ticker`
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
SELECT `ticker`, `issuer_name`, `guidance_gap_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `fiscal_quarter` = '2026Q3' AND `guidance_gap_pct` IS NOT NULL AND `guidance_gap_pct` < 0 AND `ticker` IS NOT NULL ORDER BY `guidance_gap_pct` ASC, `ticker` ASC
```

**Q6.** How has Dravmont's EPS compared with consensus over the last 8 quarters?
```sql
SELECT `fiscal_quarter`, `issuer_name`, `eps_diluted`, `consensus_eps`, `eps_surprise_pct` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` WHERE `issuer_name` IS NOT NULL AND `fiscal_quarter` IS NOT NULL AND `issuer_name` ILIKE '%Dravmont%' ORDER BY `fiscal_quarter`
```

**Q7.** How did the average revenue surprise in Semiconductors compare with Regional banks in 2026Q2 and 2026Q3?
```sql
SELECT `fiscal_quarter`, `sector`, ROUND(AVG(`revenue_surprise_pct`), 1) AS `avg_revenue_surprise_pct`, COUNT(*) AS `issuer_count`
FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
WHERE `sector` IS NOT NULL
  AND `fiscal_quarter` IS NOT NULL
  AND `sector` IN ('Semiconductors', 'Regional banks')
  AND `fiscal_quarter` IN ('2026Q2', '2026Q3')
GROUP BY `fiscal_quarter`, `sector`
ORDER BY `fiscal_quarter`, `sector`
```

**Q8.** Which 3 issuers' EPS surprise worsened most from 2026Q2 to 2026Q3?
```sql
WITH `q2` AS (
  SELECT `ticker`, `issuer_name`, `eps_surprise_pct`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` = '2026Q2'
    AND `ticker` IS NOT NULL
    AND `issuer_name` IS NOT NULL
    AND `eps_surprise_pct` IS NOT NULL
),
`q3` AS (
  SELECT `ticker`, `issuer_name`, `eps_surprise_pct`
  FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
  WHERE `fiscal_quarter` = '2026Q3'
    AND `ticker` IS NOT NULL
    AND `issuer_name` IS NOT NULL
    AND `eps_surprise_pct` IS NOT NULL
),
`ranked` AS (
  SELECT
    `q3`.`ticker`,
    `q3`.`issuer_name`,
    `q2`.`eps_surprise_pct` AS `eps_surprise_pct_2026Q2`,
    `q3`.`eps_surprise_pct` AS `eps_surprise_pct_2026Q3`,
    round(`q3`.`eps_surprise_pct` - `q2`.`eps_surprise_pct`, 1) AS `eps_surprise_change_pct_points`,
    RANK() OVER (ORDER BY (`q3`.`eps_surprise_pct` - `q2`.`eps_surprise_pct`) ASC) AS `rnk`
  FROM `q2`
  INNER JOIN `q3`
    ON `q2`.`ticker` = `q3`.`ticker`
)
SELECT
  `ticker`,
  `issuer_name`,
  `eps_surprise_pct_2026Q2`,
  `eps_surprise_pct_2026Q3`,
  `eps_surprise_change_pct_points`
FROM `ranked`
WHERE `rnk` <= 3
ORDER BY `eps_surprise_change_pct_points` ASC, `ticker` ASC;
```

**Q9.** For Specialty retail, show each issuer's EPS and revenue versus consensus in 2026Q3
```sql
SELECT `ticker`, `issuer_name`, `revenue_musd`, `consensus_revenue_musd`, `revenue_surprise_pct`, `eps_diluted`, `consensus_eps`, `eps_surprise_pct`
FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results`
WHERE `sector` = 'Specialty retail'
  AND `fiscal_quarter` = '2026Q3'
  AND `ticker` IS NOT NULL
  AND `issuer_name` IS NOT NULL
ORDER BY `issuer_name`, `ticker`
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
SELECT `r`.`ticker`, `r`.`issuer_name`, `r`.`eps_surprise_pct`, `s`.`status` FROM `capm_research_copilot_catalog`.`research`.`gold_coverage_results` AS `r` JOIN `capm_research_copilot_catalog`.`research`.`v_update_status` AS `s` ON `r`.`ticker` = `s`.`ticker` AND `r`.`fiscal_quarter` = `s`.`fiscal_quarter` WHERE `r`.`fiscal_quarter` = '2026Q3' AND `r`.`eps_surprise_pct` < -3 AND `s`.`status` <> 'approved' ORDER BY `r`.`ticker`
```

**Q12.** What is the median review time from draft ready to approval for 2026Q3 updates?
```sql
SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY `review_minutes`) AS `median_review_minutes`, count(*) AS `approved_updates` FROM `capm_research_copilot_catalog`.`research`.`v_update_status` WHERE `fiscal_quarter` = '2026Q3' AND `status` = 'approved'
```

**Q13.** Which 2026Q3 updates are late?
```sql
SELECT `ticker`, `issuer_name`, `sector`, `fiscal_quarter`, `report_date`, `status`, `owner_role`, `draft_ready_at`, `approved_at`, `review_minutes`, `is_late` FROM `capm_research_copilot_catalog`.`research`.`v_update_status` WHERE `fiscal_quarter` = '2026Q3' AND `is_late` = TRUE ORDER BY `report_date`, `ticker`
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
ORDER BY `i`.`ticker`, `missing_quarter`
```

**Q15.** Which issuers' earnings calls were flagged cautious or negative in 2026Q3?
```sql
SELECT `ticker`, `issuer_name`, `tone`, `status`, `report_date`
FROM `capm_research_copilot_catalog`.`research`.`v_update_status`
WHERE `fiscal_quarter` = '2026Q3'
  AND `tone` IN ('cautious', 'negative')
  AND `tone` IS NOT NULL
  AND `ticker` IS NOT NULL
  AND `issuer_name` IS NOT NULL
ORDER BY `tone`, `ticker`
```

