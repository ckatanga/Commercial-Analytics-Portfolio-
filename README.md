# What is a faster exploration result worth?

**Mining · Investment appraisal · Anonymised recruitment case**

A remote exploration programme has to choose between preparing samples on site, screening them early or changing the commercial terms of external testing. I compared seven options. My recommendation was to pilot preparation and screening for six weeks while continuing to confirm every sample externally. The proposed pilot budget was approximately US$108,700. The case includes no pilot results or realised savings.

[Assumptions](assumptions.json) · [Python model](lab.py) · [All seven options](options.csv) · [Tests](test_lab.py) · [Portfolio](../README.md)

![Present value of onsite preparation if accepted, when screening is added and when the laboratory repeats preparation.](../assets/lab.png)

## The decision

**Preparation and speed have different sources of value.** In the base case, 36,000 samples at an all-in US$68 cost US$2.448 million a year. A US$13.15 preparation credit on 95% of samples saves US$449,730 before local costs. After US$252,715 of site costs, the annual saving is US$197,015. The separate cost of screening needs a field benefit to justify it.

| Option | Annual lab orders | Annual cash cost | Upfront cost | Three-year NPV vs. baseline |
|---|---:|---:|---:|---:|
| Full external testing | 36,000 | $2,448,000 | $0 | $0 |
| Site preparation only | 36,000 | $2,250,985 | $165,770 | **+$263,450** |
| Screen and confirm all | 36,000 | $2,272,973 | $432,069 | −$50,752 |
| Selective testing, owned equipment | 22,752 | $1,597,342 | $432,069 | +$1,421,189 |
| Selective testing, vendor | 22,752 | $1,979,639 | $183,678 | +$836,701 |
| Rush assay | 36,000 | $4,788,000 | $0 | −$5,097,964 |
| Faster shipping | 36,000 | $2,664,000 | $0 | −$470,581 |

All figures are US dollars. Valuation is pre-tax, at 12%, with 75% realisation in year one, full benefits in years two and three and no residual value. The US$165,770 preparation investment includes the pilot. Adding it again would overstate capital needs. Payback is interpolated using undiscounted cash flows. Blank payback or return fields indicate no payback inside three years or no meaningful IRR.

## Three tests before committing capital

1. **Confirm the fee credit.** If the lab charges for preparation again on every sample, the preparation-only NPV falls to −US$716,339. Obtain written commercial and quality terms.
2. **Measure the value of earlier information.** A two-day indication arrives 78 days before the full result. Screening needs US$144,221 in recurring annual benefits, or US$1,849 per programme day saved, to beat preparation alone. Track the actual cost of avoided moves, delays and drilling decisions. Multiplying that threshold by sample count would double count the benefit.
3. **Estimate what a missed sample costs.** The cheaper routing options could leave 288 above-threshold samples unconfirmed each year. Assuming zero benefit from speed, a loss of about US$1,845 per missed hit wipes out the advantage of owned selective testing over preparation alone. The equivalent threshold against screening and confirming all samples is US$2,346. The comparator changes the answer.

## Reproduce and stress the model

From this directory, run any of these commands with Python 3.12. The calculations use only the standard library.

```bash
python lab.py
python lab.py --reject-prep
python lab.py --day-value 2000
python lab.py --miss-cost 2500
python lab.py --inputs assumptions.json --export comparison.csv
python -m unittest discover -v
```

The `npv_usd` column uses cash cost differences only. `adjusted_npv_usd` adds annual value per day earlier and deducts the assumed cost per unconfirmed hit. Both changes use the same deployment factor as the operating savings. The model calculates first-result time independently from final confirmation.

## Screening logic and provenance

- The assumed share of samples above threshold is 25%. Priority samples are 20% of all submissions and are always confirmed. The model assumes they have the same hit rate as the other samples.
- Among remaining samples the assumed sensitivity is 95% and specificity is 75%. The laboratory receives every positive and a 20% audit of negatives. Expected unconfirmed hits are 36,000 × 80% × 25% × 5% × 80% = 288. This is a count of samples. A missed discovery has a different economic meaning.
- The reduced-volume lab price includes a 5% uplift on the fee after the preparation credit. Freight is separate. Site and vendor costs are held fixed when varying volume, so larger programmes need their own capacity review.
- I used the annual workload as the volume anchor. Daily throughput multiplied by scheduled days would imply a different total. Actual operating days and utilisation would need to be reconciled before investment.
- This is a compact reconstruction of my November 2026 analysis. It uses aggregated, rounded cost assumptions to reproduce the seven option totals. The original employer brief, procurement schedules, internal documents and identities are excluded. The model does not claim that screening performance was observed or that the investment was implemented.
