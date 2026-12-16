# Evidence — Fictional name check

- **Date:** 2026-12-15
- **Rule (D-008, strict):** reject a name if a web search finds any active company, brand or trademark using it, anywhere. Accept only names with no results, a dissolved company, a place-name spelling, or fictional or demo uses.
- **Ticker rule:** made-up 4-letter tickers starting with Z, each checked against the US exchange symbol files. Every issuer is also shown with a "(synthetic)" label.
- **Sources:** [nasdaqlisted.txt](https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt) and [otherlisted.txt](https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt) (file creation time 2026-12-15 09:16), plus one web search per name ("<name>" company).
- **Tool:** `tools/name_check.py`

## Exchange-list check (run output)

```
Tessaroy     ZTSR  listed_name_hits=0 ticker_in_use=False
Varnoch      ZVRN  listed_name_hits=0 ticker_in_use=False
Pruvelle     ZPRV  listed_name_hits=0 ticker_in_use=False
Brinnoway    ZBRN  listed_name_hits=0 ticker_in_use=False
Hollinvarre  ZHLN  listed_name_hits=0 ticker_in_use=False
Yarrowcleft  ZYRW  listed_name_hits=0 ticker_in_use=False
Quendrill    ZQND  listed_name_hits=0 ticker_in_use=False
Fenwarrow    ZFNW  listed_name_hits=0 ticker_in_use=False
Drossmere    ZDRS  listed_name_hits=0 ticker_in_use=False
Orrisbay     ZORB  listed_name_hits=0 ticker_in_use=False
Dravmont     ZDRV  listed_name_hits=0 ticker_in_use=False
Ostrewick    ZOSW  listed_name_hits=0 ticker_in_use=False
Carrowmede   ZCRW  listed_name_hits=0 ticker_in_use=False
Marlowfen    ZMRF  listed_name_hits=0 ticker_in_use=False
Tibbercraft  ZTBC  listed_name_hits=0 ticker_in_use=False
Quorlane     ZQRL  listed_name_hits=0 ticker_in_use=False
{"symbols_checked": 13311, "candidates": 16, "clean": 16}
```

The tickers first proposed for the rejected issuer names (ZQLM, ZVTR, ZKLM, ZHLV, ZPLF, ZVLS, ZENH, ZWRN) were also checked, and none was in use. All 12 rejections were based on the web check.

## Web check — 28 candidates

The web result is recorded as a category only. Descriptions of, and links to, the third-party businesses found were removed from this file on 2026-12-16.

| # | Name | Web result | Verdict |
|---|---|---|---|
| 1 | Corvane | An active company exists | Reject |
| 2 | Quillmere | An active company exists | Reject |
| 3 | Vantrel | Active companies exist | Reject |
| 4 | Orrisbay | A dissolved company only | **Accept** |
| 5 | Kelmara | Active companies exist | Reject |
| 6 | Dravmont | No results (near matches only) | **Accept** |
| 7 | Halvora | An active brand and companies exist | Reject |
| 8 | Pellingford | An active company exists | Reject |
| 9 | Ostrewick | A historical place-name spelling only | **Accept** |
| 10 | Carrowmede | Fictional uses only | **Accept** |
| 11 | Velsted | A registered company exists | Reject |
| 12 | Marlowfen | Fictional demo uses only | **Accept** |
| 13 | Tibbercraft | No results (near matches only) | **Accept** |
| 14 | Ennisdale | Active companies exist | Reject |
| 15 | Quorlane | A fictional demo mention only | **Accept** |
| 16 | Wrenlowe | A trademark application exists | Reject |
| 17 | Ulvenhart | An active business exists | Reject |
| 18 | Tessaroy | An online username only, no company | **Accept** |
| 19 | Kestrovane | An active business exists | Reject |
| 20 | Varnoch | No results (near matches only) | **Accept** |
| 21 | Pruvelle | No results (near matches only) | **Accept** |
| 22 | Brinnoway | No results (near matches only) | **Accept** |
| 23 | Hollinvarre | No results | **Accept** |
| 24 | Yarrowcleft | A fictional demo use only | **Accept** |
| 25 | Quendrill | A fictional character only | **Accept** |
| 26 | Morthaven | An active business and a group use it | Reject |
| 27 | Fenwarrow | No results | **Accept** |
| 28 | Drossmere | No results (near matches only) | **Accept** |

**Result:** 16 of 28 accepted, enough for 1 firm and 15 issuers.

## Final assignment (D-010, approved 2026-12-15)

**Research firm:** Hollinvarre Capital Research (synthetic). Hollinvarre is accepted name #23; the firm has no ticker.

| Sector | Issuer (synthetic) | Ticker |
|---|---|---|
| Semiconductors | Dravmont Semiconductor | ZDRV |
| Semiconductors | Quendrill Microdevices | ZQND |
| Semiconductors | Varnoch Silicon | ZVRN |
| Semiconductors | Tessaroy Systems | ZTSR |
| Semiconductors | Orrisbay Photonics | ZORB |
| Regional banks | Carrowmede Bancorp | ZCRW |
| Regional banks | Ostrewick Financial | ZOSW |
| Regional banks | Fenwarrow Bank | ZFNW |
| Regional banks | Drossmere Bancshares | ZDRS |
| Regional banks | Brinnoway Savings | ZBRN |
| Specialty retail | Marlowfen Outfitters | ZMRF |
| Specialty retail | Tibbercraft Home | ZTBC |
| Specialty retail | Pruvelle Beauty | ZPRV |
| Specialty retail | Yarrowcleft Outdoor | ZYRW |
| Specialty retail | Quorlane Apparel | ZQRL |


Note: this check lowers the risk but can't prove no business anywhere uses a name. Very small or unindexed businesses may not show up in search results.

## Planted unknown ticker (D-012)

```
Unknownticker ZXQV  listed_name_hits=0 ticker_in_use=False
{"symbols_checked": 13311, "candidates": 1, "clean": 1}
```
