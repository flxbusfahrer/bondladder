# 05_finance: Zinstreppe unit economics

Version 2, 1 Dec 2026. Adds all age segments and Google AdSense. Files:

- `Zinstreppe_Unit_Economics.xlsx`: the model. Every result is a formula; change the blue cells. Excel recalculates on open.
- `build_unit_economics.py`: generator. Inputs are in `GLOBAL` (Bear/Base/Bull) and `SEGMENTS` (one column per age group). Rebuild with `../.venv-mac.nosync/bin/python build_unit_economics.py`. **Rebuilding overwrites the xlsx.**

## What the model does
- **Four age segments:** Students & trainees (18–25), Young professionals (26–35), Established savers (36–55), Best agers & retirees (56+).
  - Each has its own activation, conversion, accounts per user, repeat switching, non-qualification, churn, paid share and CAC, sessions, PSD2 use and support needs.
  - Results are blended by a sign-up mix, chosen on Assumptions!E5: "All ages" (25/30/30/15%) or "Young only" (45/55/0/0%, the original concept).
- **Three revenue streams:**
  1. Referral CPOs: at onboarding, then on repeat openings at *new* banks after a delay.
  2. Direct bank ad slots (CPC).
  3. **Google AdSense:** switchable. Page views × (1 − ad blockers 32%) × RPM, adjusted for 40% cookie consent. Turning it on costs 5% of referral conversion.
- **Scenarios:** Bear/Base/Bull multiply six segment drivers (activation, conversion, repeat openings, churn, paid share, paid CAC) and set the CPO and AdSense RPM. Bull = autopilot built (3× repeat openings).
- **Break-even (steady state):** sign-ups per year = fixed costs / (LTV − CAC per sign-up); active users = sign-ups × active years per sign-up.

## Results

LTV/CAC (healthy > 3x) and break-even active users:

| | Base | Bull |
|---|---|---|
| All ages | 0.32x, not reachable | 3.24x, **≈26,300 active users** |
| Young only (original) | 0.36x, not reachable | 3.40x, ≈32,600 |
| Established savers 36–55 alone | 0.29x, not reachable | 2.95x, ≈25,200 |
| 56+ alone | 0.32x, not reachable | 3.44x, ≈16,600 |
| All ages, AdSense off | 0.29x, not reachable | 3.09x, ≈28,200 |
| All ages, volume commission on 20% of money placed | 0.42x, not reachable | 3.61x, ≈22,600 |

5-year projection, same sign-up plan (5k → 90k a year):
- **Base (all ages):** cumulative −€1.61m, never profitable.
- **Bull:** profitable from month 39 for either market. Peak funding is €323k for all ages vs €302k for young only.

## Reading
1. **Broadening the market does not fix Base.** Older savers bring a higher LTV per sign-up (€3.01 for 56+ vs €1.51 for students) but cost about 2.5x more to acquire (€9.48 vs €3.78). They meet comparison portals on paid search and can't be reached through campus channels.
2. **CPOs pay per account, not per euro.** A saver with €40k earns the same €40 as one with €3k. Older savers only pay off through (a) more switching (an autopilot) or (b) volume-based commissions. With both, 56+ is the best segment.
3. **The real gain from all ages is market size.** It doesn't improve unit economics much, but the reachable pool grows from roughly 3m students plus young professionals to about 68m adults. That makes the sign-up volume Bull needs (≈19k a year) easier to reach.
4. **AdSense helps a little:** about €0.49 per active user-year, 10–14% of revenue. It lifts Base LTV/CAC from 0.29x to 0.32x and cuts the Bull break-even by 7%. It doesn't change the verdict, and it works against the "ad-blind, neutral" positioning (competitor ads, §5b UWG transparency, consent banner).
5. The concept's kill criterion still applies to Base: B2B2C via a bank remains the fallback.

## Profitable states (sheet `Profitable_States`)
Each of the 24 states combines four levers:
- **Acquisition:** paid-heavy / content-led (+€60k fixed costs) / partner-led (partner keeps 30% of referral revenue).
- **Funnel:** today / improved.
- **Repeat openings:** no autopilot / autopilot.
- **CPO:** €40 / €55.

Base scenario, all ages, with "within reach" defined as ≤ 50k active users:
- **3 of 24 states are profitable within reach.** All three need an improved funnel, the autopilot *and* a negotiated CPO:
  - content-led ≈ 33k active users
  - partner-led ≈ 36k
  - paid-heavy ≈ 43k
- **9 of 24 are profitable only at large scale** (50k–250k).
- **12 of 24 need an unrealistic scale or are never profitable.** This includes every paid-heavy state without an improved funnel.
- **No single lever is enough on its own.** The best one-lever change is content-led alone with an improved funnel: ≈ 234k.

## Review history
- v1 was reviewed by an agent acting as a Wharton finance professor: grade B+.
- Fixes in v1: repeat-referral logic, Bull scope, discounting and commission lag, false precision.
- v2 (segments, AdSense) has not been reviewed.

## Biggest open uncertainties (test first)
Real CPOs (Awin/financeAds); conversion and CAC per age group (test campaigns per segment); AdSense RPM on your own pages; whether banks pay volume-based commissions to a non-licensed referrer; licence route; VAT.
