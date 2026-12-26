On 7 October 2026 the US Treasury sold 10-year notes at a yield of 5.3%, the highest at a 10-year auction since November 2000. Primary dealers, the big firms [expected to bid at every auction](https://www.newyorkfed.org/markets/primarydealers), took only 2.5% of them, their smallest share of any 10-year auction since these figures began in 2008. This dataset has every Treasury auction since late 1979: what was offered, how much was bid, the rate, and who bought.

## What stands out

- **Dealers take far less than they did.** Primary dealers took half of notes and bonds in the 12 months to September 2012, and 11% in the 12 months to November 2026.
- **Others buy at the auction instead.** From the 12 months to May 2010 to the 12 months to November 2026, direct bidders went from 10% to 26% and indirect bidders from 47% to 62%, after a peak of 69% in mid-2025.
- **Bidders wanted those October notes.** They bid $2.77 for each dollar sold, the most for a 10-year note since January 2016, when it was the same.
- **The Treasury sold nearly $34 trillion of debt in the 12 months to November 2026**, $29 trillion of it in bills. Bills last a year at most, so much of this replaces debt falling due.

## Data

- `data/auctions.csv`: one row per auction, with amounts in dollars.
- `data/ten-year-notes.csv`: the 10-year note only, including reopenings within a year or so.
- `data/twelve-months.csv`: amounts sold and who bought, over the 12 months to each month, by type.

Dates, rates and amounts go back to October 1979 (bills to December 1979). Bid-to-cover is complete from 2000. Who bought, and how much went to the Federal Reserve, start on 7 April 2008. TIPS, which rise with inflation, start in 1997 and floating rate notes in 2014.

## Caveats

- **Buyers' shares leave out the Federal Reserve**, whose purchases come on top of the amount offered. Before April 2008 its part is inside the amount sold and can't be separated.
- **Indirect doesn't mean foreign.** Indirect bidders go through a dealer or the New York Fed. They include foreign central banks and domestic customers.
- **Reporting changed in June 2009.** Some bids once counted as a dealer's were [counted as the customer's](https://libertystreeteconomics.newyorkfed.org/2013/02/primary-dealers-waning-role-in-treasury-auctions/) from then on. Our 12-month shares start after it; single auctions in 2008 and early 2009 don't compare.
- **The amount offered changed meaning around 1997 for bills**, when it drops while the amount sold doesn't. Use the amount sold for long comparisons.
- **A reopening sells more of an existing security**, so a "9-Year 10-Month" note is a 10-year note sold again.
- **Twelve $25 million auctions are marked as tests** and left out of the other two files. The Treasury [tests its back-up system](https://home.treasury.gov/news/press-releases/sb0305) with small sales; we picked these by size.

## Source and licence

[US Treasury, Fiscal Data: Treasury Securities Auctions Data](https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/), retrieved 26 December 2026. US government work, in the public domain; the Treasury offers it ["free, without restriction"](https://fiscaldata.treasury.gov/api-documentation/#license-and-authorization). We chose the columns and worked out the shares and 12-month totals. Nothing here is investment advice.

## Upkeep

Updated daily, from Tuesday to Saturday, after the Treasury posts the previous day's results: a job checks the new figures before publishing. Figures quoted here and in the chart text are as of 24 December 2026.
