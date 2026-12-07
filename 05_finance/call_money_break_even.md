# Break-even call-money rate for Zinstreppe's suggested ladders

*Calculated 1 Dec 2026 from live user data (Neon export).*

## Result

For the ladders Zinstreppe suggests to its current users, call money would have to average about **3.5 % p.a.** to do as well.
That is about 0.45 percentage points above today's best call-money offer (3.05 % at PSD Bank West, new money only)
and about 1 point above €STR, the ECB's overnight rate (2.44 % on 19 Nov 2026).

| User | New money in fixed rungs | Break-even, all rungs | Bought today: amount | Break-even, bought today |
|---|---|---|---|---|
| 2 | €14,579 | 3.63 % | €2,579 | 3.21 % |
| 4 | €36,326 | 3.75 % | €11,500 | 3.21 % |
| 5 | €5,300 | 2.90 % | €500 | 3.00 % |
| 6 | – | – (everything stays in call money; flexible goal) | – | – |
| 7 | €91,000 | 3.43 % | €10,000 | 3.55 % |
| **All** | **€147,205** | **3.52 %** | **€24,579** | **3.44 %** |

## How it is measured

- **Data:** no user has recorded a purchase yet, so there are no actual holdings to evaluate. Instead, each user's
  ladder was rebuilt with the app's own planner. The inputs were the user's goals, budget, planned payments,
  ladder settings and tax profile, plus the live product data (snapshot of 22 Nov 2026) and the broker list
  of that snapshot.
- **Break-even of a rung:** the average call-money rate, after fees and before tax, that would leave the same amount
  by the end of the rung's term. The rung's term ends on the goal date, or earlier if the payout is re-invested.
  This is the app's own definition (`Rung.break_even` in `planner/optimizer.py`).
- **Averaging:** break-evens are weighted by amount × years invested.
- **Included:** fixed-rate rungs only (fixed deposits, Bunds). Call money and money-market ETFs are left out because
  they pay a floating rate.
- **Amounts:** new money only. Payouts that are re-invested are the same money again and are not counted twice.
- **"Bought today"** means rungs the plan would buy on 1 Dec 2026. All other rungs are planned for later.

## Caveats

- **Very small sample:** five users with a ladder. Treat the results as individual cases, not a statistic.
- **Most rungs are planned for later:** only 4 rungs (€24.6k) would be bought today. The other ~€123k are future
  purchases, priced at today's rates (users 5 and 7) or at the forward curve, the future rates implied by today's
  market prices (users 2 and 4). Their break-evens are hypothetical.
- **Not exactly what users saw:** the ladders were rebuilt as of 1 Dec 2026, not on the days users actually visited
  (22–29 Nov).
- **Missing or estimated inputs:** the export did not include which brokers each user already has an account with.
  That can change which product the planner picks. Some broker fees in the data are sample values (see
  `03_input/products/2026-11-22/SOURCES.md`).
- **Before tax is fine here:** interest from call money and from these rungs is taxed the same way (the flat 25 %
  German capital gains tax).
- **User 5 is below 3.05 % for a reason:** they only accept products where tax is deducted automatically, and the
  3.05 % offer is for new money only. The best call money open to them pays 2.6–2.75 %.

## Possible bug (open)

User 7's ladder parks cash at Smartbroker+ at **1.0 %**, although call money at 2.6–3.05 % with automatic tax
deduction is available. Because of that, one-month fixed deposits at about 2.1 % count as "beating" call money,
which pulls user 7's break-even down. The cause has not been checked yet.
