# Fixed Income Pricing and Interest Rate Modeling Framework

**2025–present · U.S. Treasury yields · Python · AWS**

What is a contract worth if it pays one dollar when the 10-year Treasury yield finishes above 4.25% tomorrow? And once a market maker buys that contract, how should the next quote change?

I built this project around those two questions. The research estimates the probability of crossing a rate threshold. The trading system uses that estimate alongside competing quotes, available capital and existing positions to decide which orders to place or withdraw.

| Project component | Where to explore it |
| --- | --- |
| Treasury pricing and calibration | [CIR and Hull–White pricing tools](https://github.com/weiyutp6/cir-treasury-pricing) |
| Order books, inventory and execution | [Offline simulator](market.py) and [worked example](demo.py) in this repository |
| Capital allocation | [The economics of intermittent liquidity incentives](research/incentive_economics.md) |

## From a yield distribution to a contract price

The **Treasury tenor** and **time to settlement** play different roles. A contract that settles tomorrow on the 10-year yield has a one-day forecasting horizon. I studied short-dated contracts across Treasury tenors from 2 to 30 years.

Let $Y_T^{(m)}$ denote the observed yield for tenor $m$ at settlement and $K$ the strike. The example contract pays $1 when the observed yield is strictly above the strike and zero otherwise. Under deterministic discounting, its value in cents is

$$
V_t = 100 D(t,T) \Pr^{Q}\!\left(Y_T^{(m)} > K \mid \mathcal{F}_t\right).
$$

Here $D(t,T)$ is the discount factor and $Q$ is the chosen pricing measure. A historical forecast estimates how often a threshold may be crossed. Turning that forecast into a price requires assumptions about risk premia. In an incomplete market, the pricing measure need not be unique.

### Why I selected CIR

I benchmarked two affine short-rate models for short-dated binary pricing. The key comparison was the probability mass above each strike. Two models can agree on the expected yield while assigning different prices to a threshold near the edge of the distribution.

| Model | Dynamics and pricing implications |
| --- | --- |
| Hull–White | Gaussian mean reversion with a time-dependent drift. The companion implementation uses a normal approximation to infer volatility from binary prices. |
| Cox–Ingersoll–Ross (CIR) | Volatility scales with the square root of the rate. With fixed parameters, the exact transition law is a scaled noncentral chi-square distribution, so its survival function gives the upper-tail probability directly for a modeled rate. |

The models produced comparable prices over the short horizons I studied. I selected CIR because it was simpler to calibrate for this application. Its dynamics are

$$
dr_t = \kappa(\theta-r_t)\,dt + \sigma\sqrt{r_t}\,dW_t.
$$

The parameter $\kappa$ controls the speed of mean reversion, $\theta$ sets the long-run level and $\sigma$ scales volatility. In the deployed model, I updated $\theta$ monthly using Federal Reserve policy rates and CPI data. This let the mean-reversion target change as policy and inflation conditions evolved.

The [companion pricing repository](https://github.com/weiyutp6/cir-treasury-pricing) includes historical CIR calibration, implied-volatility inversion and a check of exact digital prices against narrow call spreads. The monthly macroeconomic update and live trading system remain private.

## Market making in production

I deployed the Python system on AWS. Each pricing cycle connected three decisions.

1. **Estimate fair value.** Match each contract to its Treasury tenor, strike, settlement time and payoff convention. Convert the modeled tail probability into a value in cents.
2. **Evaluate competing liquidity.** Compare fair value with resting prices and available depth. Decide whether to quote, amend an existing order or withdraw it.
3. **Manage exposure.** Check available capital, open orders and inventory together. A fill changes both the position and the capacity to take additional risk.

**July–September 2026.** The deployed system earned **over $2,300 combined in liquidity incentives and trading gains**. This is a self-reported dollar amount for that period. It is not an annualized return. The public simulation uses synthetic inputs and cannot reproduce the live result.

I retired most of the rates quoting operation when intermittent incentives became difficult to rely on for capital allocation. The mortgage quoter remains in use privately. The [research note](research/incentive_economics.md) separates rewards, spread capture, adverse selection and costs.

## Run the offline example

The demo starts at the boundary between pricing and execution. It takes a supplied 56% pricing probability and a discount factor of one, giving a 56-cent fair value. It needs only Python 3.11 or later. Run these commands from the repository root.

```sh
python -B demo.py
python -B -m unittest discover -s tests
```

### One fill, two measures of P&L

| Stage | What happens | Effect |
| --- | --- | --- |
| Read the book | The best YES bid is 52¢ and the best NO bid is 40¢. | The implied YES ask is 100 − 40 = 60¢. |
| Quote | Start 3¢ either side of 56¢ and round outward to a 2¢ tick. | Bid 52¢ and offer 60¢. |
| Buy one contract | Pay 52¢ plus a 1¢ fee. | Cash falls to −53¢. At a 56¢ mark, P&L is +3¢. |
| Requote | Long one contract, shift the quote center down one tick. | Bid 50¢ and offer 58¢, making a sale more attractive to the next buyer. |
| Settle | The observed rate is 4.25%, exactly equal to the 425 bp strike. | The strict threshold pays zero. Final P&L is −53¢. |

The mark values an open position while the outcome is uncertain. Settlement replaces that estimate with the contractual cash flow. A single equality at the strike explains why the demo ends with a loss despite the positive mark.

### Simulator controls and limits

Each snapshot cancels the previous quotes. The simulator rejects empty or crossed books, clears orders for negative snapshot ages or ages above five seconds, and suppresses any quote that would breach a two-contract position limit. Orders stay strictly between 0¢ and 100¢ and cannot cross the opposing best price.

The scenario chooses which one-contract order fills. It omits queue priority, latency, margin and adverse selection. The [six tests](tests/test_market.py) cover price bounds, tick rounding, stale data, inventory limits, fees, settlement and deterministic output. All parameters here are illustrative.

[MIT license](LICENSE) · Educational research · No exchange affiliation, live order routing or investment advice.
