# Which field needs attention first?

**Agriculture · Field economics · Python, GIS and SQLite**

As founder and director of Nkwe Farm Limited, I mapped a 750-hectare property and used field records to inform crop budgets. The mapped area covers the property, including land outside production. Here I demonstrate the calculation on **three fictional maize fields totalling 45 hectares**. The coordinates have a synthetic local origin. The figures do not describe farm performance.

[GIS layer](fields.gpkg) · [Boundary vertices](vertices.csv) · [Budget inputs](budgets.csv) · [SQL](margins.sql) · [Python](farm.py) · [Results](margins.csv) · [Portfolio](README.md)

![Three illustrative maize polygons and a margin reconciliation. Field A loses K100,000, B gains K75,000 and C loses K50,000.](farm.png)

## What the farm total hides

At K5,000 per tonne and K24,000 in variable cost per hectare, gross margin falls from K545,000 to K470,000. The K75,000 decline is 13.8% of the budget. Holding price and variable cost per hectare constant isolates the effect of yield.

| Field | Area | Forecast margin per ha | Change vs. budget | Decision |
|---|---:|---:|---:|---|
| A | 20 ha | K11,000 | −K100,000 | Check the yield estimate and planted area first. |
| B | 15 ha | K16,000 | +K75,000 | Verify the improvement before using it in the next budget. |
| C | 10 ha | K1,000 | −K50,000 | Check selling price exposure. This field breaks even at K4,800/t. |

A recovery of 0.5 t/ha in A would add K50,000 at the assumed price. Spending that full amount consumes every kwacha of upside even if the recovery succeeds. At a 10% lower price, C's forecast margin drops from +K10,000 to −K15,000.

## Run the example

From this directory, with Python 3.12 and its standard library, run the following.

```bash
python farm.py
python farm.py --price 4500
python farm.py --export updated_margins.csv
python -m unittest -v test_farm
```

The price override changes both planned and forecast prices so that the reported variance still isolates yield. Compare forecast levels between runs to measure the separate price effect. Gross margins exclude fixed costs, financing and tax.

## Explore the map

Open [fields.gpkg](fields.gpkg) in QGIS and select the **fields** polygon layer. The attribute table includes hectares, planned and forecast yields, break-even yield and margin variance. Style by `variance_zmw` to see the direction of change. This is a local engineering grid in metres with a fictional origin. There is no geographic basemap or real farm location.

1. Python reads each polygon’s ordered vertices and calculates area using the shoelace formula. The last edge closes the ring.
2. The field identifier must match exactly one budget. SQL joins mapped area to each crop budget and calculates gross margin as hectares × (yield × price − variable cost per hectare).
3. The geometry export uses well-known text (WKT). The supplied GeoPackage is a static snapshot of [margins.csv](margins.csv). The three polygons were checked for validity and their union covers 450,000 m².

For a new layer, export the updated CSV and import its `wkt` column as polygon geometry using the same local metre grid. The example assumes simple polygons without holes. For real fields, use the appropriate local projection and validate overlaps, access roads and other excluded land before budgeting.
