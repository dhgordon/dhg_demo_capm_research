# Evidence 10 — Databricks App route checks and personas

Generated 2026-12-16 01:12:58 UTC by tools/generate_evidence.py from the live workspace.

Proves the Research Workbench app works. Every route returns HTTP 200 for the signed-in caller, and the same screen shows different content per persona: the caller's entitlement row is switched, then restored. Unity Catalog applies the policies through the user's own token.

## Route checks

| method | route | HTTP status | bytes |
|---|---|---|---|
| GET | /health | 200 | 15 |
| GET | / | 200 | 3133 |
| GET | /queue | 200 | 6857 |
| GET | /issuer/ZDRV | 200 | 18323 |
| GET | /issuer/ZQND | 200 | 17498 |
| GET | /genie | 200 | 1875 |
| GET | /static/style.css | 200 | 2926 |
| POST | /genie | 200 | 2514 |

## Overview as seen by the caller (text)

> This morning at a glance — 2026Q3 Shows what landed overnight, what the quality rules caught, and how far the morning's updates have got. Each number names the stage that produced it. The journey 1 · Raw files Vendor exports land in a Unity Catalog volume 666 rows across 32 feed-periods → 2 · Lakeflow Ingest, conform, quality rules 7 rows quarantined · 1 reconciliation break(s) → 3 · Unity Catalog Governed gold: sector filter, masks on unpublished fields → 4 · GenAI Tone flag and a sourced draft per reporting issuer 15 drafts → 5 · Lakebase Review workflow and history 0 approved · 0 in review → 6 · Genie and this app Questions and actions, as the signed-in person Coverage this quarter (source: gold_coverage_results and v_update_status in Unity Catalog, as you) 15 issuers reported (visible to you) 2 EPS misses (worse than −3% vs consensus) 1 EPS beats (better than +3%) 15 AI drafts ready for review 0 updates approved 0 late (not approved within 24 h of the draft) — median time from draft to approval Data quality overnight (source: Lakeflow reconciliation and quarantine tables) 31 / 32 feed-periods reconciled to vendor control totals 1 reconciliation breaks 7 rows quarantined by quality rules Break: fundamentals 2026Q3: manifest says 15, landed 17 Quarantine by rule: R5 x1; R12 x4; R4 x2

## Morning queue as P1

Signed in as: <user> · P1 Head of Capital Markets Research · sectors: ALL

| # | Issuer | Sector | EPS vs cons. | Revenue vs cons. | Guidance vs cons. | Attention score | Why | Call tone | Status | Due |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dravmont Semiconductor ZDRV | Semiconductors | -12.7% | -4.2% | -8.0% | 34.9 (incl. +5 tone) | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q | negative | new | 30 Oct 17:00 |
| 2 | Fenwarrow Bank ZFNW | Regional banks | -16.4% | -0.9% | +0.7% | 31.0 (incl. +3 tone) | EPS miss 16.4%; credit provisions +161.1% q/q | cautious | new | 30 Oct 17:00 |
| 3 | Pruvelle Beauty ZPRV | Specialty retail | +10.0% | +0.5% | -1.0% | 19.5 (incl. +3 tone) | EPS beat 10.0%; inventory +22.0% y/y | cautious | new | 30 Oct 17:00 |
| 4 | Quorlane Apparel ZQRL | Specialty retail | -1.1% | +1.0% | +1.0% | 6.1 (incl. +3 tone) |  | cautious | new | 07 Nov 17:00 |
| 5 | Varnoch Silicon ZVRN | Semiconductors | +1.8% | +1.1% | +1.0% | 3.9 |  | positive | new | 29 Oct 17:00 |
| 6 | Drossmere Bancshares ZDRS | Regional banks | -1.0% | +1.2% | -1.4% | 3.6 |  | neutral | new | 31 Oct 17:00 |
| 7 | Carrowmede Bancorp ZCRW | Regional banks | +0.7% | -1.4% | -1.3% | 3.4 |  | neutral | new | 06 Nov 17:00 |
| 8 | Tessaroy Systems ZTSR | Semiconductors | +0.0% | -1.4% | -1.3% | 2.7 |  | neutral | new | 05 Nov 17:00 |
| 9 | Orrisbay Photonics ZORB | Semiconductors | +1.0% | -1.3% | -0.2% | 2.5 |  | neutral | new | 24 Oct 17:00 |
| 10 | Quendrill Microdevices ZQND | Semiconductors | +0.0% | -1.2% | -1.0% | 2.2 |  | neutral | new | 04 Nov 17:00 |
| 11 | Marlowfen Outfitters ZMRF | Specialty retail | +0.0% | -0.8% | -1.3% | 2.1 |  | neutral | new | 03 Nov 17:00 |
| 12 | Yarrowcleft Outdoor ZYRW | Specialty retail | +0.0% | -0.6% | -1.3% | 1.9 |  | neutral | new | 07 Nov 17:00 |
| 13 | Brinnoway Savings ZBRN | Regional banks | +0.0% | +0.5% | -0.6% | 1.1 |  | neutral | new | 07 Nov 17:00 |
| 14 | Tibbercraft Home ZTBC | Specialty retail | +0.0% | -0.5% | -0.6% | 1.1 |  | neutral | new | 10 Nov 17:00 |
| 15 | Ostrewick Financial ZOSW | Regional banks | +0.0% | -0.3% | -0.5% | 0.8 |  | neutral | new | 28 Oct 17:00 |

## Morning queue as P2

Signed in as: <user> · P2 Sector analyst · sectors: Semiconductors

| # | Issuer | Sector | EPS vs cons. | Revenue vs cons. | Guidance vs cons. | Attention score | Why | Call tone | Status | Due |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dravmont Semiconductor ZDRV | Semiconductors | -12.7% | -4.2% | -8.0% | 34.9 (incl. +5 tone) | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q | negative | new | 30 Oct 17:00 |
| 2 | Varnoch Silicon ZVRN | Semiconductors | +1.8% | +1.1% | +1.0% | 3.9 |  | positive | new | 29 Oct 17:00 |
| 3 | Tessaroy Systems ZTSR | Semiconductors | +0.0% | -1.4% | -1.3% | 2.7 |  | neutral | new | 05 Nov 17:00 |
| 4 | Orrisbay Photonics ZORB | Semiconductors | +1.0% | -1.3% | -0.2% | 2.5 |  | neutral | new | 24 Oct 17:00 |
| 5 | Quendrill Microdevices ZQND | Semiconductors | +0.0% | -1.2% | -1.0% | 2.2 |  | neutral | new | 04 Nov 17:00 |

## Morning queue as P3

Signed in as: <user> · P3 Sales reader · sectors: ALL · unpublished fields hidden

| # | Issuer | Sector | EPS vs cons. | Revenue vs cons. | Guidance vs cons. | Attention score | Why | Call tone | Status | Due |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Brinnoway Savings ZBRN | Regional banks | +0.0% | +0.5% | -0.6% | hidden | RESTRICTED | RESTRICTED | new | 07 Nov 17:00 |
| 2 | Carrowmede Bancorp ZCRW | Regional banks | +0.7% | -1.4% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 06 Nov 17:00 |
| 3 | Drossmere Bancshares ZDRS | Regional banks | -1.0% | +1.2% | -1.4% | hidden | RESTRICTED | RESTRICTED | new | 31 Oct 17:00 |
| 4 | Dravmont Semiconductor ZDRV | Semiconductors | -12.7% | -4.2% | -8.0% | hidden | RESTRICTED | RESTRICTED | new | 30 Oct 17:00 |
| 5 | Fenwarrow Bank ZFNW | Regional banks | -16.4% | -0.9% | +0.7% | hidden | RESTRICTED | RESTRICTED | new | 30 Oct 17:00 |
| 6 | Marlowfen Outfitters ZMRF | Specialty retail | +0.0% | -0.8% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 03 Nov 17:00 |
| 7 | Orrisbay Photonics ZORB | Semiconductors | +1.0% | -1.3% | -0.2% | hidden | RESTRICTED | RESTRICTED | new | 24 Oct 17:00 |
| 8 | Ostrewick Financial ZOSW | Regional banks | +0.0% | -0.3% | -0.5% | hidden | RESTRICTED | RESTRICTED | new | 28 Oct 17:00 |
| 9 | Pruvelle Beauty ZPRV | Specialty retail | +10.0% | +0.5% | -1.0% | hidden | RESTRICTED | RESTRICTED | new | 30 Oct 17:00 |
| 10 | Quendrill Microdevices ZQND | Semiconductors | +0.0% | -1.2% | -1.0% | hidden | RESTRICTED | RESTRICTED | new | 04 Nov 17:00 |
| 11 | Quorlane Apparel ZQRL | Specialty retail | -1.1% | +1.0% | +1.0% | hidden | RESTRICTED | RESTRICTED | new | 07 Nov 17:00 |
| 12 | Tibbercraft Home ZTBC | Specialty retail | +0.0% | -0.5% | -0.6% | hidden | RESTRICTED | RESTRICTED | new | 10 Nov 17:00 |
| 13 | Tessaroy Systems ZTSR | Semiconductors | +0.0% | -1.4% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 05 Nov 17:00 |
| 14 | Varnoch Silicon ZVRN | Semiconductors | +1.8% | +1.1% | +1.0% | hidden | RESTRICTED | RESTRICTED | new | 29 Oct 17:00 |
| 15 | Yarrowcleft Outdoor ZYRW | Specialty retail | +0.0% | -0.6% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 07 Nov 17:00 |

(The caller's entitlement row was restored to P1.)
