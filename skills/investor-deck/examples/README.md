# Sample deck

**This is a stand-alone illustration for the investor-deck skill only.** The company ("Dukkan Ads"), its founders and its market counts are made up, and every slide says so. For one idea taken through every stage, see the full worked example at [`examples/beirut-marketing-agency/`](../../../examples/beirut-marketing-agency/) in the repo root.

`sample-deck.html` is built from `../assets/sample-deck.json`. Open it in a browser: Right arrow or Space moves on, `F` is fullscreen, `N` shows the speaker notes.

The company is the one in the forecast skill's sample. Every money figure on the slides comes from `skills/forecast-valuation/examples/beirut-marketing-agency/06-forecast-valuation/model-summary.json`: the price (USD 300 a month), the three revenue cases, break-even in month 12 (bear case: month 29), and the ask of USD 20,000 in month 13. If that sample changes, rebuild this deck:

```
python3 scripts/build_deck.py assets/sample-deck.json -o examples/sample-deck.html
```
