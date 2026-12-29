"""Field-level gross margins in a synthetic local metre grid. No GPS coordinates."""
import argparse
import csv
from contextlib import closing
from pathlib import Path
from math import isfinite, isclose
import sqlite3

HERE = Path(__file__).resolve().parent


def load_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def boundaries(filename=HERE / "vertices.csv"):
    parcels = {}
    for row in load_rows(filename):
        fid = row["field"]
        points = parcels.setdefault(fid, [])
        if not fid or int(row["vertex"]) != len(points) + 1:
            raise ValueError("Provide each field's vertices in boundary order starting at 1.")
        x, y = float(row["x_m"]), float(row["y_m"])
        if not all(map(isfinite, (x, y))):
            raise ValueError("Coordinates must be finite.")
        points.append((x, y))
    if not parcels:
        raise ValueError("Empty set of fields.")
    return parcels


def area_m2(ring):
    """Shoelace formula for a simple, hole-free polygon. Last edge is implicit."""
    if len(set(ring)) < 3:
        raise ValueError("Need at least three vertices.")
    twice_signed = sum(x * v - u * y for (x, y), (u, v) in zip(ring, ring[1:] + ring[:1]))
    if not twice_signed:
        raise ValueError("No measurable area.")
    return abs(twice_signed) / 2


def wkt(ring):
    coords = ", ".join(f"{x:g} {y:g}" for x, y in ring + [ring[0]])
    return f"POLYGON (({coords}))"


def analyse(parcels, budgets, price=None):
    keys = [b["field"] for b in budgets]
    if set(keys) != set(parcels) or len(set(keys)) != len(keys):
        raise ValueError("Each polygon must have exactly one budget and vice versa.")
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript("""
            CREATE TABLE mapped (field TEXT PRIMARY KEY, square_metres REAL CHECK(square_metres>0));
            CREATE TABLE budget (field TEXT PRIMARY KEY, plan_t_ha REAL, forecast_t_ha REAL,
                                 price_zmw_t REAL, cost_zmw_ha REAL);
        """)
        db.executemany("INSERT INTO mapped VALUES (?,?)",
                       [(f, area_m2(r)) for f, r in parcels.items()])
        for b in budgets:
            unit_price = float(b["price_zmw_t"]) if price is None else price
            values = (float(b["plan_t_ha"]), float(b["forecast_t_ha"]),
                      unit_price, float(b["cost_zmw_ha"]))
            if not all(isfinite(x) and x >= 0 for x in values) or unit_price <= 0:
                raise ValueError("Check yield, unit price and variable cost.")
            db.execute("INSERT INTO budget VALUES (?,?,?,?,?)", (b["field"], *values))
        data = [dict(r) for r in db.execute((HERE / "margins.sql").read_text(encoding="utf8"))]
    for row in data:
        if not isclose(row["forecast_zmw"] - row["budget_zmw"], row["variance_zmw"], abs_tol=0.011):
            raise ArithmeticError("Margin bridge did not reconcile.")
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--price", type=float, help="Override all maize prices in ZMW per tonne")
    p.add_argument("--export", type=Path, help="CSV including WKT in local metres")
    args = p.parse_args()
    parcels = boundaries()
    data = analyse(parcels, load_rows(HERE / "budgets.csv"), args.price)
    for r in data:
        print(f"{r['field']} | {r['ha']:g} ha | forecast K{r['forecast_zmw']:,.0f} "
              f"| change K{r['variance_zmw']:+,.0f} | K{r['forecast_zmw_ha']:,.0f}/ha")
    total = lambda name: sum(r[name] for r in data)
    print(f"{total('ha'):g} ha | K{total('budget_zmw'):,.0f} budget | "
          f"K{total('forecast_zmw'):,.0f} forecast | K{total('variance_zmw'):+,.0f} change")
    if args.export:
        with args.export.open("w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=[*data[0], "wkt"], lineterminator="\n")
            writer.writeheader()
            for row in data:
                writer.writerow(dict(row, wkt=wkt(parcels[row["field"]])))


if __name__ == "__main__":
    main()
