"""The 15 benchmark questions (D-045) with ground-truth SQL. Used by tools/genie_build_and_test.py."""
R = "capm_research_copilot_catalog.research.gold_coverage_results"
S = "capm_research_copilot_catalog.research.v_update_status"

BENCHMARKS = [
    ("Which issuers missed EPS consensus by more than 5% in 2026Q3?",
     f"SELECT ticker, issuer_name, eps_surprise_pct FROM {R} WHERE fiscal_quarter = '2026Q3' AND eps_surprise_pct < -5 ORDER BY eps_surprise_pct"),
    ("What are the top 3 issuers by attention score this quarter, and why?",
     f"SELECT ticker, issuer_name, rule_score, score_reasons FROM {R} WHERE fiscal_quarter = '2026Q3' ORDER BY rule_score DESC LIMIT 3"),
    ("How many issuers beat, were in line with, or missed EPS consensus in 2026Q3?",
     f"SELECT CASE WHEN eps_surprise_pct > 3 THEN 'beat' WHEN eps_surprise_pct < -3 THEN 'miss' ELSE 'in line' END AS outcome, count(*) AS issuers "
     f"FROM {R} WHERE fiscal_quarter = '2026Q3' GROUP BY 1 ORDER BY 1"),
    ("What was the average EPS surprise by sector in 2026Q3?",
     f"SELECT sector, round(avg(eps_surprise_pct), 1) AS avg_eps_surprise_pct FROM {R} WHERE fiscal_quarter = '2026Q3' GROUP BY sector ORDER BY sector"),
    ("Which issuers guided next-quarter revenue below consensus in 2026Q3, and by how much?",
     f"SELECT ticker, issuer_name, guidance_gap_pct FROM {R} WHERE fiscal_quarter = '2026Q3' AND guidance_gap_pct < 0 ORDER BY guidance_gap_pct"),
    ("How has Dravmont's EPS compared with consensus over the last 8 quarters?",
     f"SELECT fiscal_quarter, eps_diluted, consensus_eps, eps_surprise_pct FROM {R} WHERE ticker = 'ZDRV' ORDER BY fiscal_quarter"),
    ("How did the average revenue surprise in Semiconductors compare with Regional banks in 2026Q2 and 2026Q3?",
     f"SELECT sector, fiscal_quarter, round(avg(revenue_surprise_pct), 1) AS avg_revenue_surprise_pct FROM {R} "
     f"WHERE sector IN ('Semiconductors', 'Regional banks') AND fiscal_quarter IN ('2026Q2', '2026Q3') GROUP BY 1, 2 ORDER BY 1, 2"),
    ("Which 3 issuers' EPS surprise worsened most from 2026Q2 to 2026Q3?",
     f"SELECT q3.ticker, q2.eps_surprise_pct AS q2_eps_surprise_pct, q3.eps_surprise_pct AS q3_eps_surprise_pct, "
     f"round(q3.eps_surprise_pct - q2.eps_surprise_pct, 1) AS change_pts FROM {R} q3 JOIN {R} q2 ON q2.ticker = q3.ticker "
     f"WHERE q3.fiscal_quarter = '2026Q3' AND q2.fiscal_quarter = '2026Q2' ORDER BY change_pts ASC LIMIT 3"),
    ("For Specialty retail, show each issuer's EPS and revenue versus consensus in 2026Q3",
     f"SELECT ticker, issuer_name, eps_diluted, consensus_eps, eps_surprise_pct, revenue_musd, consensus_revenue_musd, revenue_surprise_pct "
     f"FROM {R} WHERE sector = 'Specialty retail' AND fiscal_quarter = '2026Q3' ORDER BY ticker"),
    ("How many 2026Q3 issuer updates are in each review status?",
     f"SELECT status, count(*) AS updates FROM {S} WHERE fiscal_quarter = '2026Q3' GROUP BY status ORDER BY status"),
    ("Which issuers that missed EPS consensus in 2026Q3 don't have an approved update yet?",
     f"SELECT r.ticker, r.issuer_name, r.eps_surprise_pct, s.status FROM {R} r JOIN {S} s ON s.ticker = r.ticker AND s.fiscal_quarter = r.fiscal_quarter "
     f"WHERE r.fiscal_quarter = '2026Q3' AND r.eps_surprise_pct < -3 AND s.status <> 'approved' ORDER BY r.ticker"),
    ("What is the median review time from draft ready to approval for 2026Q3 updates?",
     f"SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY review_minutes) AS median_review_minutes, count(*) AS approved_updates "
     f"FROM {S} WHERE fiscal_quarter = '2026Q3' AND status = 'approved'"),
    ("Which 2026Q3 updates are late?",
     f"SELECT ticker, issuer_name, status, draft_ready_at, approved_at FROM {S} WHERE fiscal_quarter = '2026Q3' AND is_late ORDER BY ticker"),
    ("Which issuers are missing reported results for any of the last 8 quarters?",
     f"WITH q AS (SELECT DISTINCT fiscal_quarter FROM {R}), i AS (SELECT DISTINCT ticker, issuer_name FROM {R}) "
     f"SELECT i.ticker, i.issuer_name, q.fiscal_quarter AS missing_quarter FROM i CROSS JOIN q "
     f"LEFT JOIN {R} r ON r.ticker = i.ticker AND r.fiscal_quarter = q.fiscal_quarter WHERE r.ticker IS NULL ORDER BY 1, 3"),
    ("Which issuers' earnings calls were flagged cautious or negative in 2026Q3?",
     f"SELECT ticker, issuer_name, tone FROM {S} WHERE fiscal_quarter = '2026Q3' AND tone IN ('cautious', 'negative') ORDER BY ticker"),
]
