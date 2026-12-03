# Sample output: forecast and valuation for a made-up agency

**This is a stand-alone illustration for the forecast-valuation skill only.** The company ("Dukkan Ads") and its operating inputs are made up; the comparables and the discount-rate range are real and cited. For one idea taken through every stage, see the full worked example at [`examples/beirut-marketing-agency/`](../../../../examples/beirut-marketing-agency/) in the repo root.

| File | What it is |
|---|---|
| `06-forecast-valuation/assumptions.json` | Every input, labelled. The same file as `assets/sample-assumptions.json`. |
| `06-forecast-valuation/model.xlsx` | The workbook the build script made from those inputs. |
| `06-forecast-valuation/model-summary.json` | The workbook's results as text, for the fact-checker, the critic and the deck stage. |
| `06-forecast-valuation/valuation-explained.md` | The plain-English explanation. |
| `sources.json` | The ledger for this sample. |

The sample deck in `skills/investor-deck/assets/sample-deck.json` uses this company and takes its figures from this `model-summary.json`. A test in `tests/test_build_model.py` fails if the files here no longer match what the script builds.
