# Can Zambia power three million tonnes of copper?

**Electricity demand and supply risk in Zambia, 2027–2035**

[Portfolio](README.md) · [Monte Carlo code](zambia_monte_carlo.py) · [Hourly dispatch code](zambia_dispatch_fixed.py) · [Dispatch inputs](zambia_dispatch_inputs_v2.xlsx)

Python · SciPy · Excel · 10,000 Monte Carlo paths per scenario

Zambia's [2027 Budget Speech](https://www.parliament.gov.zm/sites/default/files/images/publication_docs/2027%20Budget%20Speech_Final.pdf) sets two goals for 2031. One is to produce three million tonnes of copper a year. The other is to install 10,000 MW of generating capacity. Will that much capacity cover demand when mines run overnight and drought constrains hydro generation?

[Explore the Excel model](Zambia_Copper_Power_2027_2035.xlsx) · [Read the methods and sources](METHODOLOGY.md) · [View annual results](risk.csv)

## What changes the decision?

Moving from the projected 930,000 tonnes in 2026 to three million tonnes adds **11.12 TWh of annual grid generation**, equivalent to **1,270 MW continuously**, at the central assumptions of 5.03 MWh per additional tonne and 6.4% transmission losses.

The mix of new generation changes the likelihood of a shortage. The portfolios below all reach 10,000 MW in January 2031. The percentages describe the **4,466.5 MW of additions** above an assumed baseline that includes proposed plants.

| Share of additions, solar / dispatchable | Any shortfall in 2031 | Shortfall above 1% of annual demand | Extra firm power for 95% coverage |
|---|---:|---:|---:|
| 90% / 10% | 99.62% | 49.65% | 1,175 MW |
| 70% / 30% | 37.78% | 2.70% | 415 MW |
| 60% / 40% | 6.60% | 0.15% | 36 MW |
| 55% / 45% | 1.42% | 0.01% | 0 MW |

**The commercial question is how much power can be delivered when each mine needs it.** In the 70/30 case, the system meets all demand in at least 95% of simulations up to roughly 2.50 million tonnes. Getting to three million at the same reliability level requires about 415 MW of additional continuous supply. The cost of securing that supply is outside the model.

![Grid electricity demand under two copper scenarios and the risk of an annual shortfall above one percent for three supply strategies](Zambia_Copper_Power_Outlook.png)

## Test a copper volume

Download the [workbook](Zambia_Copper_Power_2027_2035.xlsx), open **Copper test** and change the yellow **C7** cell to a whole number between 930,000 and 3,000,000. Compare the resulting peak demand and shortfall risk across four power portfolios. The other tabs preserve the reference scenarios.

## Run the model

From the project root in a Python 3.12 virtual environment, install the dependencies, run the checks and generate a small example.

```bash
python -m pip install -r requirements.txt
python -m unittest -v test_dispatch test_risk
python audit_run.py
python zambia_monte_carlo.py --paths 100 --jobs 1 --out demo
```

The example writes CSV files to `demo/`. The published results use 10,000 paths per scenario. Run the following in a fresh output directory to reproduce the full simulation and check its results against the published tables.

```bash
python zambia_monte_carlo.py --jobs 2 --save-draws --out run
python audit_run.py --draws run
python assess.py --data run
```

The [reproduction guide](METHODOLOGY.md#reproducing-the-analysis) covers the ten capacity mixes, longer-term sensitivities and independent chronological checks. The large path arrays are generated locally to keep the repository small.

## Model design and limits

- **Demand.** Four copper trajectories share an observed 2025 mining consumption baseline. Additional consumption varies by mine energy intensity. The model retains an hourly profile for other demand.
- **Supply.** Four portfolios share the same droughts, import conditions, solar variation, thermal outages and commissioning delays. The comparison assumes new dispatchable plants deliver 85% of their rated capacity every hour and includes no battery storage.
- **Verification.** The test suite covers water conservation, batteries, imports, leap years and reproducibility. Six [central cases](dispatch_check.csv) and six [sampled paths](path_check.csv) compare the annual calculation with [hourly reservoir dispatch](hourly-dispatch.md).
- **Interpretation.** Probabilities describe the assumed scenarios. The calculation pools the national grid, allows flexible hydro scheduling and omits local transmission constraints. It cannot identify which customers lose power or how long household outages last. The 5.03 MWh/t assumption is a historical proxy. Actual new mine loads are a major uncertainty.

[Model assumptions](settings.json) · [Source register](sources.json) · [Capacity mix results](mix_sweep.csv) · [Nine-year results](period.csv)
