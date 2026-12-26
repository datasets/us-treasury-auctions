# Provenance

`treasury_securities_auctions_v2.csv.gz`: every row and column of the table "Treasury Securities Auctions Data (Updated)", US Department of the Treasury, Bureau of the Fiscal Service, Fiscal Data. Retrieved 26 December 2026 with User-Agent `DataHub (+https://datahub.io)` from https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/treasury_securities_auctions_v2 (two pages of CSV, joined; 11,241 rows, 181 columns). sha256 of the gzip file: 95d4957a7a37573f179e6869fb837e7b807279bc48580253f2f4b76465ac3658.

Dataset page: https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/ (last updated 24 December 2026, table marked "Daily").

This file is a snapshot. The scheduled job updates `data/` only, so once new auctions are published `--offline` stops rather than remove them.

## Licence

https://fiscaldata.treasury.gov/api-documentation/#license-and-authorization: "The U.S. Department of the Treasury, Bureau of the Fiscal Service is committed to providing open data as part of its mission to promote the financial integrity and operational efficiency of the federal government. The data is offered free, without restriction, and available to copy, adapt, redistribute, or otherwise use for non-commercial or commercial purposes." As a work of the US federal government it is in the public domain in the United States (17 USC 105).

## One table, no join

The dataset page has two tables. The older one, `v1/accounting/od/auctions_query`, stopped in October 2026: its last result is for 15 October and its last row 22 October. Its replacement, `treasury_securities_auctions_v2`, holds the same history and is current, so everything here comes from it alone.

We compared the two on CUSIP and auction date. All 11,154 rows of the old table are in the new one. Dates, terms, reopening, amounts offered, sold and bid, amounts by kind of bidder, the Fed's amount, rates, prices and bid-to-cover agree on every row where the old table has a result; the new one also has results for five auctions of 19 to 22 October that the old one lists without. One column differs in meaning: noncompetitive awards include those of foreign official accounts in the new table and leave them out in the old. We use the new.

TreasuryDirect's own service (www.treasurydirect.gov/TA_WS) is not used: its robots.txt disallows automated access, and the table above makes it unnecessary. One request was sent to it before we had read that file; the reply was deleted unused.

## What we changed

- Rows without a result are left out: auctions announced but not yet held, and the 4-week bill of 11 September 2001, which has none.
- `type` is worked out from the source's security type and its flags for cash management bills, inflation protection and floating rate.
- The source puts an apostrophe before negative numbers; removed. "null" is left blank. "Single-price" and "Single-Price" are made one.
- `sold_excluding_fed_usd` is the total awarded less the amount awarded to the Fed's account (SOMA). The buyers' shares are shares of it. Primary dealers, direct, indirect and noncompetitive add up to it, except on 26 January 2009 (a 10 million dollar difference in the source).
- `test_auction` is ours: an amount offered of exactly $25 million. There are 12, about one a year from 2016 to 2025, all bought entirely by primary dealers. The Treasury says it runs live small-value test auctions (https://home.treasury.gov/news/press-releases/sb0305); we have not matched each one to a notice.
- `twelve-months.csv` stops at the last month that is over. Shares start with the 12 months to May 2010, the first wholly after the June 2009 rule change (74 FR 26084, https://www.govinfo.gov/content/pkg/FR-2009-06-01/html/E9-12787.htm).

The headline was checked against the Treasury's result sheet for 7 October 2026 (https://fiscaldata.treasury.gov/static-data/published-reports/auctions-query/results/R_20261007_2.pdf): high yield 5.300%, primary dealers $984,000,000 of $39,000,031,700, bid-to-cover 2.77.
