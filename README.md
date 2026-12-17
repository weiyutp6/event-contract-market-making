# Event contract market making

How much does inventory change a quote, and what happens if a rate lands exactly on the strike? This offline Python study follows one binary contract from synthetic bids to settlement. It adapts complementary order-book pricing from a private system. The valuation inputs, quote rules, risk limits and execution simulator are new teaching examples.

## Run locally

Use Python 3.11 or later from the repository root. No package installation, network or account is needed.

~~~sh
python -B demo.py
python -B -m unittest discover -s tests
~~~

Actual simulated output

~~~text
Initial quotes (cents) {'buy': 52, 'sell': 60}
After buying one {'buy': 50, 'sell': 58}
Cash -53c | fees 1c | marked P&L 3c
Simulated settlement P&L -53c
~~~

The buyer spends 52 cents plus a one-cent fee. A 56-cent mark implies a three-cent gain. At expiry the hypothetical rate equals the 425 basis point strike. The contract requires a strictly higher observation, so the buyer loses all 53 cents.

## From book to cash

1. **Normalize bids.** Each level gives integer cents and contract count. The best YES ask is 100 minus the highest NO bid. The simulator rejects empty, locked, crossed or invalid levels.
2. **Value the claim.** At expiry YES pays $1 above the strike and zero otherwise. With deterministic discounting, value in cents is 100 times the discount factor times a supplied pricing probability. The example assumes no discount and a 56% probability. A physical forecast describes frequency. Risk preferences can change the pricing probability, which need not be unique in an incomplete market.
3. **Replace quotes.** Each snapshot cancels prior quotes. Negative ages or ages above five seconds leave no orders. Each long contract lowers the center by one tick and each short raises it by one. Add and subtract three cents, avoid crossing the opposite book, then round bids down and asks up to a two-cent grid. Omit endpoints and any side that would breach the two-contract limit.
4. **Simulate fills.** The scenario selects a resting side. Each order fills once for one contract. Cash starts at zero and includes one cent per fill in fees. Marked P&L equals cash plus signed inventory times the mark. Settlement converts inventory to cash and ends trading.

The clock advances only on updates. There is no modeled queue, latency, margin, adverse selection or probability of execution. The scripted fills provide no evidence about historical performance. See [incentive economics](research/incentive_economics.md) for a separate capital allocation discussion.

This educational research project has no exchange affiliation, offers no live trading and provides no investment advice.
