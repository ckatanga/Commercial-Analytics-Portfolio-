"""Compare operating models for geochemical sample processing, in US dollars.

Reconstruction of a case study using aggregate costs and rounded inputs.
The model uses end-of-year cash flows and reports incremental pre-tax values.
"""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def inputs(path=HERE / "assumptions.json"):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(a):
    for k, v in a.items():
        if k == "lab_accepts_preparation":
            if type(v) is not bool:
                raise ValueError("Use true or false for acceptance.")
            continue
        if type(v) not in (int, float) or not math.isfinite(v) or v < 0:
            raise ValueError(f"Check {k}")
        if k.endswith("_fraction") or k in ("sensitivity", "specificity", "first_year_realisation"):
            if v > 1:
                raise ValueError(f"{k} must be between 0 and 1")
    if a["annual_samples"] < 1 or int(a["annual_samples"]) != a["annual_samples"]:
        raise ValueError("Use a positive whole number of samples.")
    if a["preparation_credit_usd"] > a["full_assay_usd"]:
        raise ValueError("Check the avoided preparation charge.")


def routing(a):
    """Expected counts. Priority samples bypass routing and always go to the lab."""
    n = a["annual_samples"]
    priority = n * a["priority_fraction"]
    above = (n - priority) * a["above_threshold_fraction"]
    below = n - priority - above
    flagged = above * a["sensitivity"] + below * (1 - a["specificity"])
    clear = n - priority - flagged
    audited = clear * a["audit_fraction"]
    missed = above * (1 - a["sensitivity"]) * (1 - a["audit_fraction"])
    return dict(priority=priority, flagged=flagged, audited=audited,
                sent=priority + flagged + audited, unconfirmed=missed)


def investment_metrics(capital, saving, ramp, discount):
    """Three years. Skip IRR for zero initial investment or no positive receipts."""
    def pv(rate):
        return sum(cf / (1 + rate) ** t
                   for t, cf in enumerate((saving * ramp, saving, saving), 1)) - capital

    irr = payback = None
    if capital > 0 and saving > 0:
        lo, hi = -0.99999999, 1.0
        while pv(hi) > 0:
            hi = hi * 2
        for _ in range(96):
            mid = (lo + hi) / 2
            if pv(mid) > 0:
                lo = mid
            else:
                hi = mid
        irr = (lo + hi) / 2
        if capital <= saving * ramp:
            payback = capital / (saving * ramp)
        elif capital <= saving * (ramp + 2):
            payback = 1 + (capital - saving * ramp) / saving
    return pv(discount), irr, payback


def evaluate(a):
    validate(a)
    n = a["annual_samples"]
    lab, ship = a["full_assay_usd"], a["freight_usd"]
    full = lab + ship
    # Rechecks keep a portion of the preparation fee. Freight is independent.
    credit = a["preparation_credit_usd"] * (1 - a["lab_recheck_fraction"])
    prepared = lab - credit if a["lab_accepts_preparation"] else lab
    partial = prepared * (1 + a["lower_volume_price_uplift"]) + ship
    fixed = a["site_overhead_usd"]
    prep = a["preparation_only_annual_usd"] + fixed
    site = a["screen_annual_usd"] + fixed
    cap = a["screen_upfront_usd"]
    days, fast = a["turnaround_days"], a["screen_days"]
    flow = routing(a)
    sent, missing = flow["sent"], flow["unconfirmed"]
    # Name, lab orders, all-in unit invoice, site OPEX, capital, first signal, missed hits
    cases = [
        ("External lab", n, full, 0, 0, days, 0),
        ("Site preparation", n, prepared + ship, prep, a["preparation_only_upfront_usd"], days, 0),
        ("Screen and confirm all", n, prepared + ship, site, cap, fast, 0),
        ("Own selective screening", sent, partial, site, cap, fast, missing),
        ("Vendor selective screening", sent, partial, a["vendor_annual_usd"],
         a["vendor_upfront_usd"], fast, missing),
        ("Rush assay", n, a["rush_unit_usd"], 0, 0, a["rush_days"], 0),
        ("Faster shipping", n, full + a["logistics_increment_usd"], 0, 0,
         a["logistics_days"], 0),
    ]
    rows = []
    ramp, rate = a["first_year_realisation"], a["discount_rate"]
    factor = investment_metrics(0, 1, ramp, rate)[0]
    for name, count, invoice, opex, upfront, first, misses in cases:
        cost = count * invoice + opex
        saving = n * full - cost
        npv, irr, payback = investment_metrics(upfront, saving, ramp, rate)
        benefit = ((days - first) * a["annual_value_per_day_earlier_usd"]
                   - misses * a["loss_per_unconfirmed_hit_usd"])
        rows.append(dict(option=name, lab_count=count, unconfirmed=misses, signal_days=first,
                         upfront_usd=upfront, annual_cost_usd=cost, unit_cost_usd=cost / n,
                         annual_saving_usd=saving, year_1_usd=ramp * saving,
                         year_2_usd=saving, year_3_usd=saving, npv_usd=npv,
                         irr=irr, payback_years=payback, adjusted_npv_usd=npv + benefit * factor))
    prep_npv, screen_npv, select_npv = [x["npv_usd"] for x in rows[1:4]]
    annual_speed = (prep_npv - screen_npv) / factor
    thresholds = {
        "annual_speed_value_usd": annual_speed,
        "per_day_earlier_usd": annual_speed / (days - fast) if days > fast else None,
        "miss_vs_screen_all_usd": (select_npv - screen_npv) / factor / missing if missing > 0 else None,
        "miss_vs_prep_usd": (select_npv - prep_npv) / factor / missing if missing > 0 else None,
    }
    return rows, thresholds


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inputs", type=Path, default=HERE / "assumptions.json")
    p.add_argument("--export", type=Path, help="Optional output CSV")
    p.add_argument("--reject-prep", action="store_true", help="Remove the prep credit")
    p.add_argument("--miss-cost", type=float, help="USD per unconfirmed hit")
    p.add_argument("--day-value", type=float, help="Annual programme USD per day earlier")
    args = p.parse_args()
    a = inputs(args.inputs)
    if args.reject_prep:
        a["lab_accepts_preparation"] = False
    if args.miss_cost is not None:
        a["loss_per_unconfirmed_hit_usd"] = args.miss_cost
    if args.day_value is not None:
        a["annual_value_per_day_earlier_usd"] = args.day_value
    rows, thresholds = evaluate(a)
    print(f"{'Option':28s} {'Lab count':>10s} {'Annual USD':>14s} {'NPV USD':>14s} {'Adjusted NPV':>14s}")
    for r in rows:
        print(f"{r['option']:28s} {r['lab_count']:10,.0f} {r['annual_cost_usd']:14,.0f} "
              f"{r['npv_usd']:14,.0f} {r['adjusted_npv_usd']:14,.0f}")
    print("Standalone break-even thresholds with other benefits and costs set to zero")
    print({k: None if v is None else round(v, 2) for k, v in thresholds.items()})
    if args.export:
        with args.export.open("w", newline="", encoding="utf-8") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    main()
