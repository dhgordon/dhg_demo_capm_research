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

| # | Name | Web result | Verdict |
|---|---|---|---|
| 1 | Corvane | Active market-research software company; UK and Danish firms ([corvane.com](https://corvane.com/company)) | Reject |
| 2 | Quillmere | Small active Minnesota company ([record](https://statsnet.co/en/companies/us_mn/10495897862434)) | Reject |
| 3 | Vantrel | Several active companies ([vantrelholdings.com](https://vantrelholdings.com/)) | Reject |
| 4 | Orrisbay | Dissolved UK company only ([UK register](https://find-and-update.company-information.service.gov.uk/officers/ALAPhDqcstEssoZ1bvtdIc8Qg3Y/appointments?page=3)) | **Accept** |
| 5 | Kelmara | Online retailer and other companies ([kelmara.com](https://kelmara.com/)) | Reject |
| 6 | Dravmont | No results (near matches only: Dravont, Dravlon) | **Accept** |
| 7 | Halvora | Home-décor brand and other companies ([halvorabrand.com](https://halvorabrand.com/)) | Reject |
| 8 | Pellingford | UK property company ([UK register](https://find-and-update.company-information.service.gov.uk/company/05149099)) | Reject |
| 9 | Ostrewick | Historical place-name spelling only | **Accept** |
| 10 | Carrowmede | Fictional uses only ([handbook](https://julianrsterling.com/ach-payments/)) | **Accept** |
| 11 | Velsted | UK registered company | Reject |
| 12 | Marlowfen | Fictional demo uses only ([example](https://kineticwebbuilders.com/case-studies/marlowfen)) | **Accept** |
| 13 | Tibbercraft | No results (near matches only: game projects) | **Accept** |
| 14 | Ennisdale | Two UK companies ([UK register](https://find-and-update.company-information.service.gov.uk/company/01607012)) | Reject |
| 15 | Quorlane | Fictional demo mention only ([alludium.ai](https://www.alludium.ai/)) | **Accept** |
| 16 | Wrenlowe | US trademark application ([record](https://trademarks.justia.com/502/67/wrenlowe-50267193.html)) | Reject |
| 17 | Ulvenhart | Active Dutch hospitality venue ([record](https://companyinfo.nl/organisatieprofiel/exploitatie-van-hotels-geen-hotel-restaurants-pensions-en-conferentie-oorden/t-ulvenhart-b-v-ulvenhout-ac-18090222-000016972783)) | Reject |
| 18 | Tessaroy | Online username only, no company | **Accept** |
| 19 | Kestrovane | Bicycle shop ([site](https://kestrovane-bikes.quillano.com/)) | Reject |
| 20 | Varnoch | No results (near match only: Varnock) | **Accept** |
| 21 | Pruvelle | No results (near matches only: Purvelle, Primvelle) | **Accept** |
| 22 | Brinnoway | No results (near match only: Brinwave) | **Accept** |
| 23 | Hollinvarre | No results | **Accept** |
| 24 | Yarrowcleft | Fictional demo use only ([site](https://www.selfconstruct.app/outdoor-living-software/)) | **Accept** |
| 25 | Quendrill | Fictional character only ([wiki](https://www.perrypedia.de/wiki/Quendrill_Bee)) | **Accept** |
| 26 | Morthaven | Indie game developer and LARP group ([itch.io](https://morthaven.itch.io/)) | Reject |
| 27 | Fenwarrow | No results | **Accept** |
| 28 | Drossmere | No results (near match only: Drexmere) | **Accept** |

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
