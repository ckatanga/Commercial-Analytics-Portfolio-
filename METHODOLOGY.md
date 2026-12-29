# Zambia | Power for three million tonnes of copper

**2027–2035 • 29 December 2026 • 10,000 paired simulations per case**

[Power dispatch case](power-dispatch.md) · [Excel workbook](Zambia_Copper_Power_2027_2035.xlsx) · [Portfolio](README.md)

## Reading the workbook

1. Open `Zambia_Copper_Power_2027_2035.xlsx`. **Summary** compares annual demand and system reliability. **Nine years** counts entire simulated histories. **Annual risk** contains all 144 combinations of year, supply and copper path.
2. In **Copper test**, enter a whole number from 930,000 to 3,000,000 in the yellow cell **C7**. The 2031 demand, peak and chance of any supply shortfall respond to the input. The four limits in column H show the highest volumes consistent with full supply in at least 95% of 2031 trials. They do not estimate tonnes actually lost. The fixed tests at the bottom keep the three-million-tonne target.
3. Open **Capacity mix** for ten ways of building out 10 GW. **Inputs** records sources and assumptions, **Checks** compares the simplified calculation with chronological dispatch, and **Limits** contains the 10,000 sets of cutoffs used by the Excel test. The PNG summarises the comparison.
4. Use Python to change the underlying conditions and simulate new years of demand or changes in supply within the 2027–35 horizon. Only C7 is intended for interactive editing in this workbook. Editing the record of inputs in Excel will leave the original Monte Carlo paths in place.

## What the model says

Zambia’s 2027 Budget Speech sets 2031 goals of three million tonnes of copper and 10,000 MW of installed power. The Ministry of Energy’s Integrated Resource Plan (IRP) used 2040 for the same copper volume. The model holds the copper scenarios separate and assigns no odds to their attainment.

**Planning implication.** Before contracting supply, match the year each mine needs power to a credible schedule of capacity that can serve it after sunset and through dry years. Under the assumptions here, reaching 10 GW leaves widely different levels of shortfall depending on how the additional MW are delivered. This comparison does not select a least-cost portfolio. Costs, financing, project lead times beyond the assumed delays and transmission expansion need separate analysis.

| Supply at three million tonnes in 2031 | Any gap | Gap above 1% | Mean shortfall | Extra constant power for 95% coverage |
|---|---:|---:|---:|---:|
| Completed v2 fleet only | 100% | 99.84% | 8,742 GWh | 1,649 MW |
| 400 MW solar plus 100 MW dispatchable per year from 2028 | 99.76% | 76.95% | 2,976 GWh | 1,218 MW |
| 10 GW, added MW split 90% solar and 10% dispatchable | 99.62% | 49.65% | 994 GWh | 1,175 MW |
| 10 GW, 70% and 30% | 37.78% | 2.70% | 37.9 GWh | 415 MW |
| 10 GW, 60% and 40% | 6.60% | 0.15% | 1.79 GWh | 36 MW |
| 10 GW, 55% and 45% | 1.42% | 0.01% | 0.13 GWh | 0 MW |

Figures for added constant power are rounded to the nearest MW. Use the unrounded results, or round up when sizing to whole MW. A shortfall in one trial out of 10,000 gives 0.01%. The tail is too thin for precision at this level. Zero observed cases cannot establish a zero underlying risk.

With the annual additions above, **91.50%** of histories contain at least one year in 2027–35 with a gap over 1% if copper reaches three million tonnes in 2031. This falls to **15.39%** if that volume is reached in 2040 under the interpolated path. With the 2031 copper target and a 70/30 expansion to 10 GW, this nine-year probability is **34.90%**. All supply strategies start from the same fleet in 2027.

Of the 10 GW splits tested at five percentage point intervals, 55% was the highest solar share that limited the chance of *any* 2031 gap to 5% or less. That mix adds 2,456.6 MW of solar and 2,009.9 MW of dispatchable plant above the full v2 fleet. Its available dispatchable increment is 1,708.4 MW under the 85% assumption. Without additional build after 2031, any-gap risk rises to 17.24% in 2035 as non-mining demand grows. About 235 MW of additional continuous supply restores 95% coverage in 2035.

## The copper calculation

- The original flat mining block was 2,500 MW × 80% × 52% = 1,040 MW, or 9.11 TWh in 2027. The extension removes this block before adding the revised mining series. The other v2 load retains its hourly shape, with 960 MW average and 1,460 MW peak at the 2027 central inputs.
- ERB reported 9,713,242.87 MWh of 2025 mining use on transmission and 72,128.50 MWh on distribution. The 9.78537 TWh total covers all mining and reflects actual consumption, which may have been constrained. The production baseline for the same year is about 890,346 tonnes. Other mining activity in that baseline stays fixed.
- For production Q, annual mine-meter MWh equal 9,785,371.37 + (Q − 890,346) × intensity. Grid supply equals this quantity divided by 0.936. This uses the reported 6.4% transmission loss as a common proxy. Distribution losses and on-site supply are not separately modelled. Other demand is already measured at the grid.
- The Budget's 2026 projection of 930,000 tonnes is the comparison point for **incremental** power. Three million tonnes requires compound growth of 26.4% a year over five years. The 2.07 million additional tonnes at 5.03 MWh/t require **10.412 TWh at the mines, 11.124 TWh of grid generation or 1,270 MW continuously** in 2031. The illustrative 3.5–8 MWh/t range gives approximately 884–2,020 MW. This annual average differs from the firm addition needed to satisfy the reliability test because the existing and new fleets can supply part of the increase.
- The central 2031 domestic requirement is **31.82 TWh and 4,229 MW peak** with the target, versus 20.70 TWh and 2,959 MW at constant 930,000 tonnes. Central domestic energy rises to 33.75 TWh in 2035. At the target, 2031 simulated demand has a median of 32.78 TWh and a 5th–95th percentile range of 29.63–36.74 TWh. The central calculation uses modes, so it need not equal the simulated median.
- The four annual paths are constant at 930,000 tonnes, 1.5 million tonnes by 2035, three million by 2040, and three million by 2031. Each path compounds annually from 2026 and levels off when it reaches its target. The 2040 path borrows only the timing from the IRP. Its interpolated 2031 output is 1.413 million tonnes.

### The key uncertainty is electricity per tonne

The Ministry's 5.03 MWh/t estimate measures historical specific energy. Each mine’s grid requirements depend on ore grades, haulage, pumping, processing, smelting and on-site generation. The proxy produces **20.40 TWh** of central annual electricity use by all mines at three million tonnes. The IRP's Table 5.6 gives **14.853 TWh** of mining demand in 2040. The production definitions and scope may differ.

The last line on **Copper test** substitutes that entire 14.853 TWh as a flat mine-meter load in 2031 while keeping all other 2031 draws unchanged. In the 70/30 portfolio, the estimated frequency of any shortage is 0 out of 10,000 with this lower load, 9.95% at a fixed 5.03 MWh/t and 37.78% when intensity varies over 3.5–8 MWh/t. The IRP substitution is a separate sensitivity outside the sampled range. The strongest next data would be signed connection schedules and site-level annual MWh and peak MW requirements from each operator.

## Reliability and supply assumptions

An **any-gap** event means annual domestic energy unserved above 0.001 MWh (1 kWh). A **material gap** exceeds 1% of that same year's domestic demand in that trial. At central 2031 load, 1% is about 318 GWh. The first measure is sensitive to small deficits. The second captures larger shortages. A nine-year event means at least one occurrence along the same simulated history. The interval columns in the annual table measure Monte Carlo sampling uncertainty using a Wilson interval. They exclude uncertainty in assumptions and model design.

The 95% coverage test uses the smallest constant MW addition that allows all domestic demand to be served for the year in at least 9,500 of the 10,000 paths. This is an illustrative reliability goal. It gives no particular customers priority. The model does not predict household outage hours, mine-specific cuts, electricity tariffs or the economic feasibility of a production target.

- **Installed capacity.** The 5,533.5 MW v2 baseline is the completed scenario fleet including proposed plants. The Budget reports 4,722 MW at the time of its speech. The model baseline comprises 3,176 MW hydro, 1,127.5 MW solar, 1,035 MW coal and 195 MW oil. The two proposed 300 MW coal blocks start in April and July 2027 before a common delay of 0, 6, 12 or 24 months, with assumed weights 45%, 25%, 20% and 10%.
- **Build dates.** The annual case adds 400 MW solar and 100 MW generic dispatchable every January from 2028 through 2035. The 10 GW portfolios add 4,466.5 MW in equal January steps from 2028 through 2031 and then stop. All quoted shares apply to the additions. The 10 GW target is assumed in service by January 2031. Each new dispatchable MW contributes 0.85 MW every hour, a strong assumption that ignores fuel constraints and correlated outages. No battery is included.
- **Thermal and trade.** Each 300 MW block has two independently sampled 150 MW units. The 135 MW block is one unit. Weekly availability probabilities are 80% on the first 300 MW block and 70% on the others. Oil contributes 35% of its rating. Imports have an assumed annual triangular limit of 200 / 400 / 550 MW. Firm exports reserve 150 MW at all times. Optional exports get no priority. The export sensitivity changes the assumed obligation only.
- **Water.** The Kariba water budget is fixed at 11.5 billion m³ for 2027, assuming half the joint 23 billion m³ reported by the Zambezi River Authority. Later annual budgets use 8 / 11.5 / 18 billion m³. The Itezhi-Tezhi (ITT) inflow is 3 / 5 / 7.5 billion m³ and Kafue Gorge Upper local inflow is 0.55 / 0.8 / 1.2 billion m³. ITT draws down from 3 to 2.5 billion m³ once in 2027. Subsequent years keep the closing volume, and annual water budgets give no repeated credit for opening water in transit. Hydro availability is 83% / 90% / 95%. The fleet holds back 120 MW on large hydro.
- **Correlations.** One Gaussian score for Kafue hydrology follows an AR(1) process with persistence 0.55. ITT inflow, local inflow and run-of-river availability share its percentile. Latent Kariba and import correlations with Kafue are 0.65 and 0.55. These are assumed correlations on normal scores. Poor water conditions can persist and coincide with lower imports.
- **Other draws.** Lower / mode / upper denote triangular assumptions. Mining intensity is 3.5 / 5.03 / 8 MWh/t and non-mining annual growth is 2% / 4.5% / 7%. Each is drawn once per path. Other demand gets independent 2% annual noise. Run-of-river capacity factor is 45% / 60% / 70%. Solar uses 20% / 23% / 25% with 10% relative weekly noise and a 95% hourly output cap.

These distributions are illustrative. Recalibrate them with hourly unconstrained demand, power purchase obligations, reservoir records, unit outages and verified project schedules. The national model omits grid congestion, local outages, additional electrification plans beyond the other-demand curve and distinct mine load shapes. It also allows perfect foresight and high flexibility in water allocation. These choices can understate real operational risks.

## How hourly adequacy is calculated

All fleets and copper trajectories use the same simulated conditions each year. The seed is 20261229. A path covers 78,888 hours, including the 2028 and 2032 leap days. The fast computation uses the full set of hourly residual loads. Separate chronological reservoir optimisations check a sample of paths.

1. Calculate hourly non-mining demand plus firm exports less available solar, run-of-river, coal, oil and imports. Sort this residual from highest to lowest and form its cumulative sum R(k) over the k highest hours. Mining demand M and available new dispatchable supply F are flat in each year.
2. For station i with available output Pᵢ and energy allowance Eᵢ, the most power it can supply across k hours is bounded in MWh by the smaller of kPᵢ and Eᵢ. With combined hydro MW cap P after reserve, define H(k) as the smaller of kP and the sum of those station bounds.
3. The minimum annual unserved MWh for these flexible budgets is the positive part of the maximum of R(k) + k(M − F) − H(k) across k. The signed firm need is the maximum of (R(k) − H(k)) / k + M − F. A negative value represents spare continuous MW. The formulas follow from the maximum flow bound on every subset of hours. For any size k the highest residual hours impose the tightest constraint.
4. A path's 2031 copper cutoff is the target tonnage less signed firm need × hours × (1 − losses) / MWh per tonne. Count the paths below the selected tonnage for the any-gap estimate. The workbook uses the 501st smallest cutoff for 95% coverage, rounding down to whole tonnes and respecting the tested range.

This calculation retains annual water and power limits while relaxing the within-year timing of releases, some operating limits and transmission. It estimates the best possible use of those resources within the simplifications. The chronological checks restore travel delays, storage and terminal water rules. For stochastic checks, sampled thermal and PV availability are combined as a curtailable series so the comparison isolates the timing of water.

## Quality checks

- Eight Monte Carlo tests cover energy conversions, leap years, capacity, water, draw reproducibility and the original assumptions. Thirty small random linear programmes independently check energy shortfalls and firm requirements.
- The six deterministic hourly comparisons agree on annual shortages to better than 0.000001 GWh. Across six additional stochastic paths the largest discrepancy was 0.003149 GWh, approximately 3.15 MWh. These tests address numerical consistency. They cannot establish the probability of a future drought or plant delay.
- `audit_run.py` reconciles the workbook to the published CSV files. The optional `--draws` argument checks regenerated simulation arrays against the published results.

## Reproducing the analysis

Use Python 3.12 and the dependency versions in [requirements.txt](requirements.txt). From the repository root, run the following commands in a virtual environment. A single worker uses less memory.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -v
python audit_run.py
python zambia_monte_carlo.py --jobs 2 --save-draws --out run
python audit_run.py --draws run
python assess.py --data run
python mix_sweep.py --jobs 2 --out run/mix_sweep.csv
python late_years.py --jobs 2 --out run/late_years.csv
python validate_dispatch.py --jobs 2 --out run/dispatch_check.csv
python validate_paths.py --jobs 2 --out run/path_check.csv
```

The main simulation uses [settings.json](settings.json) and the [dispatch inputs](zambia_dispatch_inputs_v2.xlsx). An existing nonempty output directory results in a new timestamped subfolder. Use the printed run path in the following commands. Keep the original settings and seed for the reference tests. For new experiments, copy the JSON and pass `--settings my_settings.json` to the main program. The supplemental mix and validation scripts read the default settings.

The workbook contains fixed simulation results plus an interactive volume test. New Python runs generate CSV files. Run `python plot.py` to create a fresh chart in `run_charts/` from the published tables. The mix, later-year and dispatch checks use `run_checks/` by default. The commands above send those outputs to the specified run folder.

The nine binary files of individual trials are generated locally with `--save-draws` to keep this repository small. In each annual file, `ens` (unserved TWh) and `need` (signed firm MW) are indexed by fleet, copper path and trial. The arrays `total` (domestic TWh), `peak` and `mining_mw` are indexed by copper path and trial. Trial 1 has index 0. The input seed is 20261229. The hourly dispatch model and its tests are described in the [dispatch notes](hourly-dispatch.md).

## Public references

1. [2025 copper output](https://www.worldbank.org/content/dam/theworldbankgroupasset/img/2026/479200_003_Zambia%20MM%20Country%20Compact_Web.pdf#page=16) — Metals and Minerals Country Compact, outcome indicators. The figure is approximate.
2. [2026 projection and targets](https://www.parliament.gov.zm/sites/default/files/images/publication_docs/2027%20Budget%20Speech_Final.pdf) — 2027 Budget Speech, paragraphs 24 and 45–47. Targets apply to 2031.
3. [Mining demand and grid losses](https://www.erb.org.zm/wp-content/uploads/files/esr2025.pdf#page=65) — ERB Energy Sector Report 2025, Table 3-7 and the system loss paragraph below it.
4. [Energy per tonne](https://www.moe.gov.zm/wp-content/uploads/2022/08/Zambia-Energy-Efficiency-Strategy-and-Action-Plan-2022.pdf#page=41) — Energy Efficiency Strategy and Action Plan 2022. The copper mining figure is a proxy for marginal grid use.
5. [Kariba allocation](https://zambezira.org/sites/default/files/COMMUNIQU%C3%89_44TH%20ZRA%20COM%20MEETING_4%20DEC%202026.pdf#page=2) — ZRA Council communiqué, 4 December 2026, item 5. The model assigns half of the 23 billion m³ joint budget to Zambia.
6. [Later copper expansion](https://www.moe.gov.zm/irp/?refresh=698752032c3e31770476035&wpdmdl=1144&wpdmpro=summary-report#page=38) — Ministry of Energy IRP, section on mining and Tables 5.2 and 5.6. The later case uses only the 2040 timing.
7. [National copper strategy](https://www.mmmd.gov.zm/?p=3159) — Ministry of Mines and Mineral Development. The three-million-tonne objective is a policy target.

All remaining scenario weights are modelling choices or assumptions inherited from the supplied v2 dispatch files.
