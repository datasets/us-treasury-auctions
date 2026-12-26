#!/usr/bin/env python3
"""Every US Treasury auction result since 1979, from the Treasury's Fiscal Data service.

python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
"""
import calendar, csv, datetime, gzip, io, json, re, sys, time, urllib.request
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
URL = 'https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/treasury_securities_auctions_v2'
RAW = ROOT / 'archive' / 'treasury_securities_auctions_v2.csv.gz'
CANCELLED = {('912795GS4', '2001-09-11')}   # called off, no result; add a pair here if the Treasury cancels another auction
CMB, TIPS, FRN = 'Cash management bill', 'TIPS', 'Floating rate note'
BUYERS_FROM = '2008-04-07'                  # first auction with amounts by kind of buyer
SHARES_FROM = '2010-05'                     # first 12 months wholly after the June 2009 change in how dealers' customers are counted

def get(query):
    req = urllib.request.Request(URL + '?' + query, headers={'User-Agent': 'DataHub (+https://datahub.io)'})
    for i in range(5):
        try: return urllib.request.urlopen(req, timeout=180).read().decode('utf-8-sig')
        except OSError as e:
            if i == 4 or 400 <= getattr(e, 'code', 500) < 500: raise
            time.sleep(10 * (i + 1))

if '--offline' not in sys.argv:
    total = json.loads(get('page%5Bsize%5D=1'))['meta']['total-count']
    text = ''
    for p in range(1, -(-total // 10000) + 1):
        t = get(f'sort=record_date,cusip&page%5Bsize%5D=10000&page%5Bnumber%5D={p}&format=csv')
        head, body = t.split('\n', 1)
        assert p == 1 or head == text.split('\n', 1)[0], 'pages differ'
        text = (text or head + '\n') + body.rstrip('\n') + '\n'
    n = sum(1 for _ in csv.reader(io.StringIO(text))) - 1
    assert n == total, ('short download', n, total)
    RAW.write_bytes(gzip.compress(text.encode(), 9, mtime=0))
src = [{k: '' if v == 'null' else v.lstrip("'") for k, v in r.items()} for r in csv.DictReader(io.StringIO(gzip.decompress(RAW.read_bytes()).decode()))]

def num(r, k): return float(r[k]) if r[k] else None
def pct(a, b): return f'{100 * a / b:.2f}'
def day(s): return datetime.date.fromisoformat(s)

# rows with a result; the rest are announced for a coming date, or were called off
done = [r for r in src if r['grand_total_par_awarded']]
newest = max(r['comp_auction_close_date'] for r in done)
if '--offline' not in sys.argv: assert (datetime.date.today() - day(newest)).days <= 12, ('source has stopped', newest)
for r in src:
    k = (r['cusip'], r['comp_auction_close_date'])
    assert r['grand_total_par_awarded'] or k[1] >= newest or k in CANCELLED, ('no result', k, 'if it was cancelled, add it to CANCELLED')
out, seen = [], set()
for r in sorted(done, key=lambda r: (r['comp_auction_close_date'], r['maturity_date'], r['cusip'])):
    d, k = r['comp_auction_close_date'], (r['cusip'], r['comp_auction_close_date'])
    assert k not in seen and re.fullmatch(r'\d{4}-\d\d-\d\d', d) and d <= r['issue_date'] < r['maturity_date'], ('key or dates', k)
    seen.add(k); bill = r['security_type'] == 'Bill'
    # since October 2026 the source leaves blank the flags that can't apply
    assert r['security_type'] in ('Bill', 'Note', 'Bond') and r['reopening'] in ('Yes', 'No') and (r['cash_management_bill'] in ('Yes', 'No') or not bill) and (bill or (r['inflation_protected'] in ('Yes', 'No') and r['floating_rate'] in ('Yes', 'No'))), ('flags', k)
    kind = CMB if r['cash_management_bill'] == 'Yes' else TIPS if r['inflation_protected'] == 'Yes' else FRN if r['floating_rate'] == 'Yes' else r['security_type']
    offered, bid, sold = num(r, 'offering_amt'), num(r, 'grand_total_par_recog'), num(r, 'grand_total_par_awarded')
    assert offered and 2e7 < offered < 1e12 and .5 < sold / offered < 3 and bid >= sold, ('amounts', k, offered, bid, sold)
    rate = num(r, 'high_rate' if bill else 'high_discnt_margin' if kind == FRN else 'high_yield')
    assert rate is not None and -3 < rate < 20 and num(r, 'high_price') and 5 < num(r, 'high_price') < 200, ('rate or price', k, rate)
    assert not bill or r['investment_rate'], ('no investment rate', k)
    cover = num(r, 'bid_to_cover_ratio'); fed = num(r, 'soma_noncomp_par_awarded'); who = ['', '', '', '']; public = ''
    if d >= BUYERS_FROM:
        assert None not in (cover, fed), ('blank', k)
        parts = [num(r, c) for c in ('prim_deal_comp_par_awarded', 'dir_bid_comp_par_awarded', 'indir_bid_comp_par_awarded', 'subtot_noncomp_inside_awrd')]
        assert None not in parts and min(parts) >= 0, ('buyers blank', k)
        public = sold - fed
        assert abs(sum(parts) - public) <= 1e7, ('buyers do not add up', k, sum(parts), public)
        assert abs((bid - num(r, 'soma_noncomp_par_recog')) / public - cover) < .011, ('bid to cover', k)
        who = [pct(x, public) for x in parts]; parts = [int(x) for x in parts]; fed, public = int(fed), int(public)
    else: parts = ['', '', '', '']; fed = ''
    assert cover is None or 1 <= cover < 15, ('bid to cover', k, cover)
    out.append(dict(auction_date=d, cusip=r['cusip'], type=kind, term=r['security_term'], original_term=r['original_security_term'], reopening=r['reopening'].lower(),
        issue_date=r['issue_date'], maturity_date=r['maturity_date'], auction_format=r['pricing_method'].capitalize(), test_auction='yes' if offered == 2.5e7 else 'no',
        offered_usd=int(offered), bid_usd=int(bid), sold_usd=int(sold), sold_to_fed_usd=fed, sold_excluding_fed_usd=public, bid_to_cover=r['bid_to_cover_ratio'],
        yield_pct=r['high_yield'], discount_rate_pct=r['high_rate'], investment_rate_pct=r['investment_rate'], discount_margin_pct=r['high_discnt_margin'], coupon_pct=r['int_rate'], price=r['high_price'],
        primary_dealers_usd=parts[0], direct_bidders_usd=parts[1], indirect_bidders_usd=parts[2], noncompetitive_usd=parts[3],
        primary_dealers_pct=who[0], direct_bidders_pct=who[1], indirect_bidders_pct=who[2], noncompetitive_pct=who[3]))
assert len(out) >= 11234 and out[0]['auction_date'] == '1979-10-31', ('short file', len(out))

# against what is published: nothing may vanish, history may not be rewritten wholesale, new rows must be near the last of their kind
published = ROOT / 'data' / 'auctions.csv'
old = {(r['cusip'], r['auction_date']): r for r in csv.DictReader(open(published))} if published.exists() else {}
new = {(r['cusip'], r['auction_date']): r for r in out}
assert not set(old) - set(new), ('auctions vanished', sorted(set(old) - set(new))[:5])
changed = 0
for k, o in old.items():
    n = {c: str(v) for c, v in new[k].items()}
    lost = [c for c in o if o[c] and not n.get(c)]; assert not lost, ('value vanished', k, lost)
    changed += any(o[c] != n.get(c) for c in o)
assert changed <= 50, ('history rewritten', changed)
last = {}
for r in out:
    g = (r['type'], r['term'] if r['type'] == 'Bill' else r['original_term']); v = float(r['yield_pct'] or r['discount_rate_pct'] or r['discount_margin_pct'])
    o = old.get((r['cusip'], r['auction_date'])); was = o and float(o['yield_pct'] or o['discount_rate_pct'] or o['discount_margin_pct'])
    assert not o or abs(v - was) < .5, ('published rate changed', r['auction_date'], g, was, v)
    if old and not o and g in last:
        gap = (day(r['auction_date']) - day(last[g][0])).days
        assert gap > 100 or r['type'] == CMB or abs(v - last[g][1]) < 1.5, ('jump', r['auction_date'], g, last[g], v)
    last[g] = (r['auction_date'], v)
dates = sorted({r['auction_date'] for r in out if r['auction_date'] > '1988'})
assert all((day(b) - day(a)).days <= 9 for a, b in zip(dates, dates[1:])), 'gap between auctions'
for t in ('4-Week', '8-Week', '13-Week', '26-Week'):   # sold every week
    ds = sorted(r['auction_date'] for r in out if r['type'] == 'Bill' and r['term'] == t and r['auction_date'] > '2019'); assert (day(newest) - day(ds[-1])).days <= 12 and all((day(b) - day(a)).days <= 12 for a, b in zip(ds, ds[1:])), ('weekly bill missing', t)

def write(name, rows):
    with open(ROOT / 'data' / name, 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)

real = [r for r in out if r['test_auction'] == 'no']
ten = [r for r in real if r['type'] == 'Note' and r['original_term'].startswith('10-Year') and r['term'].startswith(('9-Year', '10-Year'))]   # leaves out four sales in 2008 and 2019 of old 10-year notes with only 3 to 7 years left
months10 = {r['auction_date'][:7] for r in ten}
end = newest[:7]   # this month is not over, so summaries stop at the month before
months = [f'{y}-{m:02d}' for y in range(1980, int(end[:4]) + 1) for m in range(1, 13) if f'{y}-{m:02d}' < end]
assert all(m in months10 for m in months if m >= '2009-01'), 'a month without a 10-year note'
SETS = {'Bills': ('Bill', CMB), 'Notes and bonds': ('Note', 'Bond'), 'TIPS': (TIPS,), 'Floating rate notes': (FRN,), 'All': ('Bill', CMB, 'Note', 'Bond', TIPS, FRN)}
by = defaultdict(lambda: [0] * 7)
for r in real:
    for s, kinds in SETS.items():
        if r['type'] in kinds:
            b = by[r['auction_date'][:7], s]; b[0] += 1; b[1] += r['offered_usd']; b[2] += r['sold_usd']
            if r['auction_date'] >= BUYERS_FROM:
                for i, c in enumerate(('sold_excluding_fed_usd', 'primary_dealers_usd', 'direct_bidders_usd', 'indirect_bidders_usd')): b[3 + i] += r[c]
year = []
for i in range(11, len(months)):
    for s in SETS:
        w = [by[m, s] for m in months[i - 11:i + 1] if (m, s) in by]
        t = [sum(x) for x in zip(*w)]
        if not t: continue
        if s in ('TIPS', 'Floating rate notes') and months[i - 11] < {'TIPS': '1997-01', 'Floating rate notes': '2014-01'}[s]: continue
        sh = months[i] >= SHARES_FROM
        year.append(dict(month=months[i], type=s, auctions=t[0], offered_usd_bn=f'{t[1] / 1e9:.1f}', sold_usd_bn=f'{t[2] / 1e9:.1f}', sold_excluding_fed_usd_bn=f'{t[3] / 1e9:.1f}' if sh else '',
            primary_dealers_pct=pct(t[4], t[3]) if sh else '', direct_bidders_pct=pct(t[5], t[3]) if sh else '', indirect_bidders_pct=pct(t[6], t[3]) if sh else ''))
write('auctions.csv', out)
write('ten-year-notes.csv', [{c: r[c] for c in ('auction_date', 'cusip', 'term', 'reopening', 'yield_pct', 'bid_to_cover', 'offered_usd', 'sold_excluding_fed_usd', 'primary_dealers_pct', 'direct_bidders_pct', 'indirect_bidders_pct')} for r in ten])
write('twelve-months.csv', year)
print('auctions', len(out), 'to', newest, '| ten-year', len(ten), '| twelve-months', len(year), 'to', months[-1], '| changed', changed)
