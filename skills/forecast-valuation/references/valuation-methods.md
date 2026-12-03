# Valuation methods: reference note

Last checked: 2026-12-01. Every source below was opened on that date. The list, with each figure used, is in `sources.json` next to this file.

This note is a fallback. The scout's fresh search always wins. If a figure here is older than what the scout finds, use the scout's figure and cite it from the project's `sources.json`. Figures from this note are cited in a project only after the page is opened again and added to the project ledger.

The worked examples use round numbers made up for teaching. They are not market facts.

## The words

| Word | Plain meaning |
|---|---|
| Free cash flow | The cash the business makes in a period after paying its costs and tax. |
| Discount rate | The yearly return an investor needs. Money you get later is worth less than money today, and risky money is worth less than safe money. The rate measures both. |
| Present value | What a future amount is worth today: the amount divided by (1 + discount rate) once for each year you wait. |
| Terminal value | One number that stands for every year after the forecast ends. |
| Multiple | Company value divided by a yearly figure, usually revenue. "2 times revenue" means the company is valued at twice what it sells in a year. |
| Enterprise value | The value of the business itself, before adding its cash and taking off its loans. |
| Pre-money value | What the company is worth just before an investor's money goes in. |
| Post-money value | Pre-money value plus the new investment. |
| Dilution | An owner's share shrinking because the company sells new shares to someone else. |
| Exit | The day investors get paid: the company is sold or lists on a stock market. |

## 1. Discounted cash flow (DCF)

**What it is.** Add up the cash the business is expected to make, after shrinking each year's cash to today's money.

**Formula.**

- Present value of one year = free cash flow in year n / (1 + r)^n, where r is the discount rate [R8].
- Terminal value at the end of the last forecast year N = free cash flow in year N x (1 + g) / (r - g), where g is the growth rate for ever after [R9].
- Value of the business = sum of the present values + terminal value / (1 + r)^N.
- Value of the company to its owners = value of the business + cash - loans.

**Worked example.** Free cash flow of 10,000, then 20,000, then 30,000. Discount rate 50 percent. Growth for ever after, 3 percent.

- Year 1: 10,000 / 1.5 = 6,667. Year 2: 20,000 / 2.25 = 8,889. Year 3: 30,000 / 3.375 = 8,889. Sum: 24,444.
- Terminal value: 30,000 x 1.03 / (0.50 - 0.03) = 65,745. In today's money: 65,745 / 3.375 = 19,480.
- Value of the business: 24,444 + 19,480 = 43,924.
- The same cash at a 30 percent discount rate is worth 85,273. The discount rate is the input that moves the answer most.

**Which discount rate.** A listed company's cost of capital is far too low for a start-up. In January 2026 the average cost of capital of US listed companies was 6.96 percent, and 7.81 percent for the 52 listed advertising companies [R4]. Venture investors ask for much more. Damodaran's table of target returns by stage gives 50 to 70 percent for a start-up, 40 to 60 percent for first stage, 35 to 50 percent for second stage and 25 to 35 percent for a company close to listing [R2]. He explains that these rates are high because they include the chance that the company does not survive [R2]. The returns venture funds actually earned were much lower: 21.4 percent a year over 20 years for early and seed funds, measured in 2007 [R2].

There are two honest ways to handle failure risk. Use one of them, not both:

1. A high target rate from the table above, which already includes failure. This is what `build_model.py` does. The rate is an input and is labelled.
2. A lower rate plus an explicit chance of failure: value = value if it survives x chance of survival + value if it fails x chance of failure [R2].

**How many new businesses survive.** Of US private-sector establishments opened in the year to March 2025, 78.9 percent were still open in March 2026. Of those opened in the year to March 2021, 47.2 percent were still open five years later. Of those opened in the year to March 2016, 34.2 percent were still open ten years later [R10]. These figures cover all new US business locations, not start-ups only and not other countries.

**When investors trust it.** When the company has real revenue, steady margins and a few years of history, so the forecast rests on something.

**When they do not.** For a company with no revenue. Every input is a guess, and the answer depends heavily on the terminal value: Damodaran notes it can be 90 percent, 100 percent or more of a young company's value today [R2], and a general guide says the terminal value usually makes up a large part of a DCF [R9]. Many early-stage investors skip the DCF and still expect the founder to know the cash forecast behind it.

**What to say to an investor.** Give the DCF as "what the cash in our plan is worth if the plan happens and you need X percent a year", and show the sensitivity table. Never present it as a precise number.

## 2. The VC method

**What it is.** Work backwards from the investor's exit. Estimate what the company could sell for in the exit year, then divide by the return the investor needs. The result is the most the company can be worth today with their money in it.

**Where it comes from.** William Sahlman and Daniel Scherlis described it in a Harvard Business School note first published in 1987 and revised in 2009. The abstract describes forecasting a future value, for example five years out, and discounting it at a high rate, for example 50 percent [R1]. The full note is paid; only its public page was read for this file.

**Formula.**

- Exit value = revenue (or profit) in the exit year x a multiple taken from comparable companies [R5].
- Post-money value today = exit value / target return multiple [R6]. The same thing with a yearly rate: exit value / (1 + target rate)^years [R5].
- Pre-money value = post-money value - investment [R6].
- Share the investor needs = investment / post-money value [R5].
- If later rounds will sell more shares, the investor's share shrinks before the exit. To end with the share they need, they must start with more: share needed today = share needed at exit / (1 - share sold later). That lowers today's value: post-money after dilution = post-money x (1 - share sold later).

**Published examples.**

- MIT course notes: a company expected to be worth USD 100 million in five years, discounted at 50 percent a year, has a post-money value of USD 13.2 million. A USD 5 million investment then buys 38.0 percent, and the pre-money value is USD 8.2 million. In the same notes, a first investor must start at 40.7 percent to still hold 38 percent after a second round [R5].
- Bill Payne: an exit value of USD 60 million and a target of 30 times the money give a post-money value of USD 2 million. With USD 0.5 million invested, the pre-money value is USD 1.5 million. He adds that later dilution can cut the return by 3 to 5 times, which is one reason early investors ask for multiples that large [R6].

**Worked example.** Revenue in year 5 of 1,000,000. Comparable companies sell for 2 times revenue. The investor needs 10 times their money. Later rounds will sell 30 percent of the company. The founder wants to raise 50,000.

- Exit value: 1,000,000 x 2 = 2,000,000.
- Post-money before dilution: 2,000,000 / 10 = 200,000.
- Post-money after dilution: 200,000 x (1 - 0.30) = 140,000.
- Pre-money: 140,000 - 50,000 = 90,000.
- Investor's share today: 50,000 / 140,000 = 35.7 percent. At exit, after dilution: 25 percent. Check: 25 percent of 2,000,000 is 500,000, which is 10 times 50,000.
- A multiple of 10 over 5 years is the same as 58 percent a year. A rate of 50 percent a year for 5 years is a multiple of 7.6.

**When investors trust it.** It is how many venture investors think about a deal, so it predicts what they will offer. It works when a large exit is plausible and there are real comparable sales to take the multiple from.

**When they do not.** Damodaran's criticisms [R2]: the forecast becomes something to bargain over, which invites inflated numbers; a short forecast and a multiple from today's market hide the uncertainty and do not remove it; building failure risk into one fixed rate assumes the risk never changes; and adding the new money to the pre-money value is only right if the money stays in the company. The method also says little about a business that will never be sold. For a small service business it often gives a very low or negative value. That is a real finding: the business may suit a loan, a grant or its own revenue better than venture money.

**Keep it consistent.** The target multiple and the DCF discount rate describe the same investor. If the DCF uses 50 percent a year and the exit is in year 5, the multiple that matches is 7.6. If they differ, say why.

## 3. Comparables

**What it is.** Look at what similar companies are worth as a multiple of their revenue, and apply that multiple to your revenue.

**Formula.**

- Multiple of each comparable = its enterprise value / its yearly revenue.
- Take the middle value (the median) of the set.
- Multiple used = median x (1 - discount for being small and private).
- Value of the business = multiple used x your revenue for the chosen year. If the chosen year is later than year 1, divide by (1 + discount rate) for each extra year of waiting.
- Value of the company = value of the business + cash - loans.

**Worked example.** Three comparables at 1.0, 2.0 and 4.0 times revenue. The median is 2.0. With a 50 percent discount the multiple used is 1.0. Year 1 revenue of 12,000 gives a business value of 12,000. Add 1,000 of cash: 13,000.

**Where to find multiples.**

- Sector averages: Damodaran publishes revenue multiples for every US sector each January. In the January 2026 table the 52 listed advertising companies averaged 2.12 times revenue (enterprise value to sales), and the whole market of 5,994 companies averaged 3.97 [R3]. Open the table and take the row for the founder's sector.
- Named listed companies: the statistics page of a market data site gives enterprise value divided by sales. Record the date.
- Deals: a press release or filing that states both the price and the target's revenue. These are rare for small private companies. Do not estimate a missing figure.

**What venture rounds are priced at.** These are round prices, not revenue multiples, and they describe US venture-backed companies only. The median seed round in 2026, to 30 September, was priced at USD 18.3 million pre-money, up from USD 16.0 million in 2025, while the median seed cheque fell from USD 3.4 million to USD 3.0 million. The median Series A was USD 60.3 million pre-money (USD 48.1 million in 2025) with a median cheque of USD 17.4 million (USD 13.7 million in 2025) [R7]. Simple arithmetic on those medians (cheque divided by pre-money plus cheque) gives about 14 percent sold at seed and about 22 percent at Series A. The medians come from different deals, so treat these as a rough guide to dilution, not a published figure. A founder outside the US, or one not building a venture-scale company, should not expect these prices.

**When investors trust it.** When the comparables are truly alike in size, growth, margin and country, and recent.

**When they do not.** When the set is cherry-picked, old, or far larger than the company. Damodaran's advice for young companies [R2]: prefer revenue multiples to profit multiples, apply them to future revenue and bring the value back to today, allow for the chance of not surviving, and remember that multiples of listed companies overstate what a private company is worth, because its owners cannot sell easily and cannot spread their risk. His own example uses a 10 percent discount for the first of those reasons alone [R2].

**The rule in this plugin.** A comparable enters the model only with a source that was opened. If fewer than the minimum can be verified, the workbook shows "Not enough public comparables" and no number. Say that to the founder plainly and list what was searched.

## 4. Two quick checks for a company with no revenue

These do not go in the workbook. They help a founder sanity-check a pre-revenue ask, and angels may mention them.

**Scorecard (Bill Payne).** Start from the median pre-money value of recent pre-revenue deals in the same region. Score the company against a typical deal on each factor, multiply each score by its weight, add them up, and multiply the median by the total [R11]. The maximum weights are:

| Factor | Weight up to |
|---|---|
| Strength of the management team | 30 percent |
| Size of the opportunity | 25 percent |
| Product or technology | 15 percent |
| Competitive environment | 10 percent |
| Marketing, sales channels, partnerships | 10 percent |
| Need for additional investment | 5 percent |
| Other | 5 percent |

Payne's own example: scores of 125, 150, 100, 75, 80, 100 and 100 percent give a total of 1.155. Multiplied by a median of USD 4.5 million, that is just over USD 5.2 million [R11]. Check: 0.30 x 1.25 + 0.25 x 1.50 + 0.15 x 1.00 + 0.10 x 0.75 + 0.10 x 0.80 + 0.05 + 0.05 = 1.155. His USD 4.5 million was a 2019 figure for US angel deals. The method is only as good as the local median, so the scout must find a current one for the founder's region or the method is not used.

**Berkus (Dave Berkus).** Give the company up to USD 500,000 for each of five things it already has: a sound idea, a prototype, a quality management team, strategic relationships, and a product rollout or first sales. That caps a pre-revenue company at USD 2 million, or USD 2.5 million once it has rolled out [R12]. In his 2016 update Berkus says the USD 500,000 is a suggestion: each user should set the maximum and the list of risks to fit the place and the industry, and he gives USD 1.5 million per element for a data start-up in Silicon Valley against USD 500,000 in Nebraska [R13]. He also says the method stops applying once the company has revenue, because revenue then gives a better basis [R12].

**When investors trust them.** As a quick cross-check by angels at the very first round. **When they do not.** For any company with revenue, and wherever the starting median or the cap per element has not been set from local, current deals.

## Why the three methods disagree

| Method | What it counts | What pulls the number down | What pulls it up |
|---|---|---|---|
| DCF | All the cash in the forecast, for ever | A high discount rate; losses in the early years | Cash paid out before the exit; a long, profitable future |
| VC method | Only the sale price in the exit year | The return multiple; later dilution; the size of the raise | A high exit multiple; fast revenue growth |
| Comparables | What the market pays today for each unit of revenue | The discount for being small and private; low revenue today | A hot market for the sector |

They answer three different questions: what is the plan's cash worth, what can a venture investor pay, and what is the market paying. A founder should be able to give all three and say which question the listener is asking.

## What we could not check

- Carta's "State of Private Markets" and "State of Pre-Seed" pages refused automated readers on 2026-12-01. No Carta figure is used in this note. The scout should try again.
- The full text of the Sahlman and Scherlis note is paid. The formula here is taken from the MIT course notes and from Payne, which both cite or describe the method.
- No public source of revenue multiples for small private service companies outside the US was found. Listed companies and US sector averages are the nearest open data, which is why the model applies a discount and why that discount is an assumption.

## Sources

| Id | Publisher and title | Published | URL |
|---|---|---|---|
| R1 | Harvard Business School, W. Sahlman and D. Scherlis: A Method For Valuing High-Risk, Long-Term Investments: The "Venture Capital Method" (Background Note 288-006) | 1987-07, revised 2009-10 | https://www.hbs.edu/faculty/Pages/item.aspx?num=6515 |
| R2 | Aswath Damodaran, NYU Stern: Valuing Young, Start-up and Growth Companies: Estimation Issues and Valuation Challenges | 2009-05 | https://pages.stern.nyu.edu/~adamodar/pdfiles/papers/younggrowth.pdf |
| R3 | Aswath Damodaran, NYU Stern: Price to Sales Ratios (revenue multiples by sector, US), data as of January 2026 | 2026-01 | https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/psdata.html |
| R4 | Aswath Damodaran, NYU Stern: Cost of Equity and Capital (US), data as of January 2026 | 2026-01 | https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/wacc.html |
| R5 | MIT OpenCourseWare, A. Schoar: 15.431 Entrepreneurial Finance, lecture 1, New Venture Valuation | 2011 | https://ocw.mit.edu/courses/15-431-entrepreneurial-finance-spring-2011/4a2e49e2bb9d4dbfe0bb7b89cccb1016_MIT15_431S11_lec01.pdf |
| R6 | Kauffman Foundation (entrepreneurship.org), W. Payne: Valuation of Pre-revenue Companies: The Venture Capital Method | 2007-07-01 | https://www.entrepreneurship.org/articles/2007/07/valuation-of-prerevenue-companies-the-venture-capital-method |
| R7 | PitchBook and NVCA: Q3 2026 PitchBook-NVCA Venture Monitor, data as of 2026-09-30 | 2026-10 | https://nvca.org/wp-content/uploads/2026/10/Q3-2026-PitchBook-NVCA-Venture-Monitor.pdf |
| R8 | Corporate Finance Institute: Discounted Cash Flow DCF Formula | 2019-01-02 | https://corporatefinanceinstitute.com/resources/valuation/dcf-formula-guide/ |
| R9 | Corporate Finance Institute: DCF Terminal Value Formula | 2020-03-31 | https://corporatefinanceinstitute.com/resources/financial-modeling/dcf-terminal-value-formula/ |
| R10 | US Bureau of Labor Statistics: Business Employment Dynamics, Table 7, Survival of private sector establishments by opening year | data to 2026-03 | https://www.bls.gov/bdm/us_age_naics_00_table7.txt |
| R11 | Angel Capital Association, B. Payne: Scorecard Valuation Methodology (Rev 2019): Establishing the Valuation of Pre-revenue, Start-up Companies | 2019-10-21 | https://angelcapitalassociation.org/blog/blog-scorecard-valuation-methodology-rev-2019-establishing-the-valuation-of-pre-revenue-start-up-companies/ |
| R12 | Dave Berkus: The Berkus Method: Valuing an Early Stage Investment | 2012-03-25 | https://berkus.com/the-berkus-method-valuing-an-early-stage-investment/ |
| R13 | Dave Berkus: After 20 years: Updating the Berkus Method of valuation | 2016-11-04 | https://berkus.com/25-years-updating-the-berkus-valuation-method/ |

All retrieved 2026-12-01.
