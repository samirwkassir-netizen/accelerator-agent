# What the company is worth: Dukkan Ads

Written on: 2026-12-01. Currency: USD. Forecast: 36 months from January 2027.

Illustrative example. Dukkan Ads and its inputs are made up to show the format: 53 of the 54 inputs are labelled agent assumption and marked "Illustration". The comparables and the discount-rate range are real and cited.

Figures marked (model) are results of the formulas in model.xlsx. The same figures are in model-summary.json, and their inputs are in assumptions.json, each labelled founder, source or agent assumption. This is a planning tool, not financial, tax or legal advice.

## 1. The short answer

- Discounted cash flow: USD 69,037 (model).
- VC method: USD 5,055 before the investor's money goes in (model).
- Comparables: USD 38,165 (model).

Talk about a range of roughly USD 38,000 to USD 69,000. The VC method is far lower because it asks a different question: what could an investor pay and still earn venture-style returns? For a small agency the answer is "very little", and that tells you which investors to talk to.

## 2. The forecast in three cases

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue, year 1 (model) | USD 10,629 | USD 39,202 | USD 69,330 |
| Revenue, year 2 (model) | USD 33,075 | USD 112,321 | USD 214,208 |
| Revenue, year 3 (model) | USD 51,694 | USD 194,797 | USD 394,774 |
| Clients at the end of year 3 (model) | 19.4 | 57.0 | 107.8 |
| Break-even month (model) | 29 | 12 | 3 |
| Month cash runs out (model) | 8 | never | never |
| Extra money needed (model) | USD 13,953 | USD 0 | USD 0 |

Break-even month means the first month from which the company makes an operating profit every month to the end of the forecast. Operating profit is revenue minus all running costs, before tax.

- Bear: sales start two months late, the agency wins half as many clients, loses almost one in ten each month and has to charge USD 250. No investor comes in. The founders' USD 5,000 is gone in month 8.
- Base: two new clients a month in year 1, rising to four in year 3. One client in twenty leaves each month. Cash never falls below USD 2,651 (model), so the plan survives on the founders' own money.
- Bull: three new clients a month from the start, fewer leave, and the retainer holds at USD 330.

## 3. The assumptions that matter most

All of these are estimates in this example. In a real run each would come from the founder or a source where possible.

- Assumption (agent): two new clients a month in year 1, three in year 2 and four in year 3, because two founders selling part of each week close about one client every two weeks, and referrals and account managers add to that later.
- Assumption (agent): 5 percent of clients leave each month (this is called churn), because small shops cancel often. The bear case uses 9 percent.
- Assumption (agent): a retainer of USD 300 per client per month, rising 5 percent a year.
- Assumption (agent): serving a client costs USD 60 a month plus 5 percent of revenue in payment fees. That leaves a gross margin of 75.0 percent (model). Gross margin is the share of revenue left after the direct cost of serving clients.
- Assumption (agent): each founder is paid USD 800 a month from month 4, and each account manager costs USD 1,500 a month and looks after about 20 clients.
- The discount rate is 50 percent a year, the bottom of the 50 to 70 percent range of returns that venture investors target for start-up stage companies [S1].

## 4. Method 1: discounted cash flow (DCF)

A DCF adds up the cash the business is expected to make and shrinks each future year to today's money. The shrinking uses a discount rate: the yearly return an investor needs for waiting and for taking the risk.

Free cash flow is the cash left after costs and tax. In the base case it is USD -1,148 in year 1, USD 20,402 in year 2 and USD 48,576 in year 3 (model). Years 4 and 5 assume revenue grows 25 and then 15 percent with the same cash margin: USD 60,720 and USD 69,829 (model).

- Those five years are worth USD 43,885 today (model).
- The terminal value is one number that stands for every year after year 5. It is USD 153,028 at the end of year 5, which is USD 20,152 in today's money (model). That is 31.5 percent of the business value (model).
- Value of the business: USD 64,037. Add the USD 5,000 in the bank: USD 69,037 (model).

The rate is high because most new companies do not get this far, and the 50 percent already includes that risk [S1]. It moves the answer more than anything else:

| Discount rate | Growth after year 5: 2% | 3% | 4% |
|---|---|---|---|
| 30% | USD 146,877 | USD 150,111 | USD 153,593 |
| 40% | USD 95,932 | USD 97,225 | USD 98,589 |
| 50% | USD 68,425 | USD 69,037 | USD 69,675 |
| 60% | USD 51,747 | USD 52,069 | USD 52,403 |
| 70% | USD 40,836 | USD 41,020 | USD 41,209 |

All figures in the table are (model). Investors trust a DCF when a company has real revenue and steady margins. Before the first client, every input is an estimate, so treat this as "what the plan is worth if the plan happens". In the bear case the same method gives USD -4,154 (model): the plan burns more cash than it earns back.

## 5. Method 2: the VC method

The VC method works backwards from the day an investor gets paid, called the exit, when the company is sold.

1. Revenue in year 5 is USD 280,021 (model). Assumption (agent): a buyer pays 0.85 times revenue, which is the middle comparable less a 40 percent discount. Exit value: USD 238,018 (model).
2. The investor needs 7.6 times their money in five years, the same as 50 percent a year. USD 238,018 / 7.6 = USD 31,318 (model). This is the post-money value: what the company can be worth today with the investor's money already in it.
3. Assumption (agent): one later round sells another 20 percent of the company. That shrinks the first investor's share, which is called dilution, so they can pay less today: USD 25,055 (model).
4. Take off the USD 20,000 the founders want to raise. Pre-money value, meaning the value before the new money: USD 5,055 (model).

To earn that return the investor would need 79.8 percent of the company (model). No founder should accept that, and no venture investor would offer it. The method is saying that a USD 20,000 cheque at venture-style returns does not fit a business this size. In the bear case the result is below zero, USD -14,901 (model).

## 6. Method 3: comparables

This method looks at what the market pays for similar companies, as a multiple of one year of revenue. A multiple of 1.41 means a company is valued at 1.41 times its yearly sales.

| Comparable | Company value / revenue | As of | Fair match? |
|---|---|---|---|
| Omnicom Group [S3] | 1.31 | 2026-12-01 | Global listed agency group. Far larger. |
| Stagwell [S4] | 1.41 | 2026-12-01 | Smaller listed network with a digital focus. Still far larger. |
| Publicis Groupe [S5] | 1.62 | 2026-12-01 | Global listed agency group. |
| WPP [S6] | 0.70 | 2026-12-01 | Global listed agency group. The lowest of the set. |
| US advertising sector, 52 listed companies [S2] | 2.12 | 2026-01 | Sector average. Includes ad technology companies, which trade higher. |

The middle value is 1.41 (model). Assumption (agent): a 40 percent discount, because these are global listed groups and a two-person agency is riskier and cannot be sold easily. Multiple used: 0.85 (model). Applied to year 1 revenue of USD 39,202: USD 33,165. Add the cash: USD 38,165 (model).

No sale of a small agency in Lebanon with a published price and revenue was found, so none is listed. Listed giants are the nearest open data, which is why the discount is large and why it is an estimate.

## 7. Why the three numbers disagree

- The DCF counts every year's cash, including USD 43,885 of cash in today's money that the owners collect before any sale (model).
- The VC method counts only the sale price in year 5, shares it with later investors, asks for 7.6 times the money, and takes the USD 20,000 raise off the top.
- Comparables look at year 1 revenue only, when the agency is still small: USD 39,202 (model).

Each answers a different question: what the plan's cash is worth, what a venture investor can pay, and what the market pays for agency revenue today.

## 8. Which number to quote, and how to defend it

Quote a range, not a point: "Between about USD 38,000 and USD 69,000 today. The low end is what listed agencies trade at, cut by 40 percent for our size. The high end is the cash in our plan, discounted at 50 percent a year."

What the raise would cost at each end: USD 20,000 / (USD 38,165 + USD 20,000) = 34 percent of the company, or USD 20,000 / (USD 69,037 + USD 20,000) = 22 percent.

Be straight about fit. The base case never runs out of cash without the investment, and the VC method shows the business cannot pay venture-style returns. This is a profitable small business, which suits its own revenue, a small loan, or an angel who is happy with a share of yearly profit. It does not suit a venture fund.

## 9. What an investor will push back on

1. "Why two new clients a month?" It is an estimate with no sales history behind it. Halve it in the Assumptions sheet: that is the bear case, and cash runs out in month 8.
2. "Small shops close. Is 5 percent churn too low?" Possibly. At 9 percent, with the other bear inputs, the company needs USD 13,953 more (model).
3. "USD 800 a month is not a real salary." Correct. Raise founder pay in the Assumptions sheet and watch profit and the DCF fall. The value partly rests on underpaid founders.
4. "Your comparables are global giants." Yes. They are the only verified multiples. The 40 percent discount is a judgement, and the lowest comparable is 0.70.
5. "Why 50 percent?" It is the bottom of the published range for start-ups [S1]. At 70 percent the DCF is USD 41,020 (model).
6. "Who buys this in year 5?" Nobody is lined up. The exit value is an assumption, and if there is no sale the VC method gives nothing.

## 10. What we could not find

- Every operating input is an illustration. A real run replaces them with the founder's figures and sourced benchmarks.
- No verified sale price of a small private agency in Lebanon or the region.
- A current tax rate, inflation figure and payment fee for Lebanon: the sample uses placeholders and says so.
- Standing warning from the build: on the VC method the investor would need 80 percent of the company in the base case. Section 5 and section 8 explain what that means.
- The model leaves out unpaid invoices and stock, depreciation, sales tax, and loan interest.

## 11. Say it in your own words

- DCF: "If our plan happens, the cash it makes is worth about USD 69,000 today to someone who wants 50 percent a year."
- VC method: "A venture investor who needs 7.6 times their money could only value us at about USD 5,000 before a USD 20,000 cheque, so we are not a venture deal."
- Comparables: "Listed agencies trade around 1.4 times revenue. Cut that by 40 percent for our size and our first-year revenue makes us worth about USD 38,000."
