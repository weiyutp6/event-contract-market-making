# When liquidity rewards are intermittent

The project owner judged the interest-rate incentive too intermittent to rely on for recurring revenue and chose to preserve the engineering work. That judgment concerns reliability. It does not establish whether trading was profitable.

For a hypothetical month, measure every term in expected dollars over that same month.

~~~text
Expected P&L = expected liquidity rewards
             + expected gross spread capture
             - expected adverse-selection losses
             - expected execution and exchange costs
             - expected capital opportunity costs
             - expected operating costs
~~~

Gross capture measures the favorable distance from the contemporaneous reference value at each fill, before fees and subsequent price moves. Measure adverse selection separately using unfavorable changes in that reference after fills over a fixed interval. Using an already marked, fee-adjusted spread here would double count costs.

If an inactive month pays zero, expected rewards equal the probability of activity times the expected reward conditional on activity. For example, a hypothetical 40% chance of an active month and $100 expected when active contribute $40 in expectation. Competition, participation and eligibility can all change that conditional amount.

Fixed costs continue in inactive months. Compare the remaining trading contribution with those costs and alternative uses of capital. This example supplies neither realized returns nor a break-even estimate.
