# The case worked by hand

`assumptions.json` in this folder is a case small enough to check on paper. `expected.json` holds the answers worked out below. The tests build the workbook from the same inputs and compare, to the cent. All three cases use the same inputs, so each gives the same answers.

## Inputs

- 10 customers from day one. No new customers, none lost.
- Price 100 a month. Cost to serve one customer 20 a month.
- Rent 300 a month from month 1. One set-up cost of 2,000 in month 1. No team cost.
- Tax 20 percent. No price or cost increases.
- Cash at the start 1,000. No loans.
- The founder wants to raise 1,500, but it never arrives in the forecast (month 0).
- Discount rate 25 percent. Terminal growth 0. Revenue growth in years 4 and 5: 0.
- VC method: exit in year 5 at 2 times revenue, the investor needs 4 times their money, 25 percent sold in later rounds.
- Comparables: 1.0, 2.0 and 4.0 times revenue, a 50 percent discount, applied to year 1.

## Month by month

Revenue each month: 10 x 100 = 1,000. Cost to serve: 10 x 20 = 200. Gross profit: 800.

| Month | Operating profit | Running total | Tax | Free cash flow | Cash at the end |
|---|---|---|---|---|---|
| 1 | 800 - 300 - 2,000 = -1,500 | -1,500 | 0 | -1,500 | 1,000 - 1,500 = -500 |
| 2 | 800 - 300 = 500 | -1,000 | 0 | 500 | 0 |
| 3 | 500 | -500 | 0 | 500 | 500 |
| 4 | 500 | 0 | 0 | 500 | 1,000 |
| 5 | 500 | 500 | 20% x 500 = 100 | 400 | 1,400 |
| 6 to 36 | 500 | up by 500 a month | 100 | 400 | up by 400 a month |

Tax starts in month 5 because the first-month loss of 1,500 has to be earned back first.

- Tax in year 1: months 5 to 12, 8 x 100 = **800**.
- Free cash flow in year 1: -1,500 + 3 x 500 + 8 x 400 = **3,200**. Years 2 and 3: 12 x 400 = **4,800** each.
- Revenue in year 1: 12 x 1,000 = **12,000**.
- Cash at the end of month 36: 1,000 + 3,200 + 4,800 + 4,800 = **13,800**.
- Break-even month: month 1 loses money and every later month makes money, so **2**.
- First month cash is below zero: **1**. Runway: **0** months. Lowest cash: **-500**. Extra money needed: **500**.

## DCF

Years 4 and 5: revenue stays at 12,000. Free cash flow margin in year 3 is 4,800 / 12,000 = 40 percent, so free cash flow is 4,800 in each.

| Year | Free cash flow | Discount factor at 25% | Present value |
|---|---|---|---|
| 1 | 3,200 | 1 / 1.25 = 0.8 | 2,560.000 |
| 2 | 4,800 | 0.64 | 3,072.000 |
| 3 | 4,800 | 0.512 | 2,457.600 |
| 4 | 4,800 | 0.4096 | 1,966.080 |
| 5 | 4,800 | 0.32768 | 1,572.864 |

- Sum of present values: **11,628.544**.
- Terminal value: 4,800 x (1 + 0) / (0.25 - 0) = **19,200**. In today's money: 19,200 x 0.32768 = **6,291.456**.
- Value of the business: 11,628.544 + 6,291.456 = **17,920**.
- Value of the company: 17,920 + 1,000 cash - 0 loans = **18,920**.

## VC method

- Exit value: 12,000 x 2 = **24,000**.
- Post-money before later rounds: 24,000 / 4 = **6,000**.
- After 25 percent dilution: 6,000 x 0.75 = **4,500**.
- Pre-money: 4,500 - 1,500 = **3,000**.
- Check: the investor holds 1,500 / 4,500 = 33.3 percent today and 25 percent at exit. 25 percent of 24,000 is 6,000, which is 4 times 1,500.

## Comparables

- Median of 1.0, 2.0 and 4.0 is **2.0**. After the 50 percent discount: 1.0.
- Value of the business: 12,000 x 1.0 = 12,000. Year 1, so no waiting.
- Value of the company: 12,000 + 1,000 = **13,000**.
