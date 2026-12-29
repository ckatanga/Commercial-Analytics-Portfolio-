# Chiyangi Ronald Katanga | Commercial analytics

[Mining economics](lab-economics.md) · [Agricultural GIS](farm-gis.md) · [Power dispatch](power-dispatch.md) · [Portfolio PDF](Chiyangi%20Ronald%20Katanga%20-%20Commercial%20Analytics%20One-Pager.pdf) · [LinkedIn](https://www.linkedin.com/in/chiyangi-katanga-9a0988422/)

![Commercial analytics across mining, agriculture and power in Zambia](cover.png)

I work in commercial finance and analytics in Zambia. These projects show how I use operating data to decide where to invest, which cost to challenge and when a plan needs to change.

## Selected projects

| Case study | Decision | What changes the answer |
|---|---|---|
| [Mining economics](lab-economics.md) | Should an exploration team prepare samples on site? | A laboratory fee credit moves the three-year NPV from **−US$716,339** to **+US$263,450**. |
| [Agricultural GIS](farm-gis.md) | Which field needs attention first? | In a 45 ha example, Field A loses **K100,000** against budget. The farm total shows a smaller **K75,000** decline. |
| [Power dispatch](power-dispatch.md) | Can 10,000 MW support three million tonnes of copper? | Changing the mix of new capacity cuts the share of simulations with a shortfall above 1% of annual demand from **49.65%** to **2.70%**. |

## 01 / Mining economics

[Read the mining case](lab-economics.md) · [Compare seven options](options.csv) · [Inspect assumptions](assumptions.json) · [Python model](lab.py)

I would confirm the laboratory's fee credit in writing before buying equipment. Faster screening could bring forward field decisions by 78 days. To justify the extra cost over sample preparation alone, the team would need to demonstrate about US$144,221 in recurring annual benefits.

![Three-year value of site preparation under different laboratory terms](lab.png)

## 02 / Agricultural GIS

[Read the agricultural case](farm-gis.md) · [GIS layer](fields.gpkg) · [SQL calculation](margins.sql) · [Python model](farm.py) · [Field results](margins.csv)

I mapped a 750 ha property at Nkwe Farm for budget planning. This illustration uses three fictional fields to protect private farm data. I would investigate Field A's yield forecast first. Field C needs a separate price review because a 10% fall in price would turn its K10,000 margin into a K15,000 loss.

![Illustrative field map and gross margin variance by field](farm.png)

## 03 / Copper and electricity

[Read the power dispatch case](power-dispatch.md) · [Excel model](Zambia_Copper_Power_2027_2035.xlsx) · [Ten generation mixes](mix_sweep.csv) · [Methods](METHODOLOGY.md) · [Hourly dispatch](hourly-dispatch.md)

I would match the date each mine needs electricity to the supply available after sunset and through dry years. I compared two ways to reach 10,000 MW by 2031, running 10,000 simulations for each. When solar made up 90% of the additions, 4,965 simulations left more than 1% of annual domestic demand unmet. At 70% solar, with dispatchable plants making up the balance, that count fell to 270.

Both scenarios assume the new dispatchable plants can supply 85% of their rated capacity every hour. Results depend on mine loads, water availability and plant performance. The analysis does not price the investments.

![Risk of a shortfall above 1% of annual demand across ten mixes of new supply](power.png)

## Try the analysis

In the [Excel workbook](Zambia_Copper_Power_2027_2035.xlsx), change the yellow cell **C7** on **Copper test** to compare 2031 copper volumes.

To run the code, download the repository, extract the files and open a terminal in the directory containing this README. The mining and farm examples use the Python 3.12 standard library.

```bash
python lab.py --reject-prep
python farm.py --price 4500
```

For the full set of tests, the workbook audit and a short power simulation, use a Python 3.12 virtual environment.

```bash
python -m pip install -r requirements.txt
python check_portfolio.py
python zambia_monte_carlo.py --paths 100 --jobs 1 --out demo
```

The [reproduction guide](METHODOLOGY.md#reproducing-the-analysis) covers the 10,000-path results. The [hourly model notes](hourly-dispatch.md) explain the water balances, battery operation and year-end storage assumptions.

The mining case is an anonymised reconstruction. The field budgets are synthetic. The power study is an independent scenario analysis using public sources and explicit assumptions.
