"""Size the decisions in contribution and check what the proposed holdout could detect.

Prices and margins come from docs/unit-economics.csv. The costs below are fictional estimates
from Engineering. All of them were fixed before the values were calculated.
"""

import argparse
from math import sqrt
from pathlib import Path
from statistics import NormalDist

from run import HERE, analyse

Z = NormalDist().inv_cdf
DAY_RATE = 600  # EUR per engineering or analyst day
TRACE_DAYS = 3  # follow mobile clicks through the basket and payment records
FIX_DAYS = 15  # change the mobile basket, if the trace finds a defect
RUN_DAYS_PER_MONTH = 2  # keep the card working: stock rules, tracking and support
COHORT_WEEKS = 10  # the mature opportunities started over ten weeks


def parity(rows):
    """Extra verified purchases and contribution if mobile pairs converted at the desktop rate for each product."""
    orders = value = variance = 0
    for product in sorted({row["product"] for row in rows}):
        mobile, desktop = (next(r for r in rows if r["product"] == product and r["initial_device"] == device)
                           for device in ("Mobile", "Desktop"))
        m, d = mobile["adopted"] / mobile["tried"], desktop["adopted"] / desktop["tried"]
        orders += mobile["tried"] * (d - m)
        value += mobile["tried"] * (d - m) * mobile["contribution_eur"]
        variance += (mobile["tried"] * mobile["contribution_eur"]) ** 2 * (
            m * (1 - m) / mobile["tried"] + d * (1 - d) / desktop["tried"])
    return orders, value, value - Z(.975) * sqrt(variance), value + Z(.975) * sqrt(variance)


def detectable(sd, per_arm, power=.8, tail=.025):
    """Smallest difference in a mean between two equal arms that a two-sided 5% test finds at this power."""
    return (Z(1 - tail) + Z(power)) * sd * sqrt(2 / per_arm)


def power(sd, per_arm, difference, tail=.025):
    """Chance that a two-sided 5% test between two equal arms detects this difference in a mean."""
    return NormalDist().cdf(difference / (sd * sqrt(2 / per_arm)) - Z(1 - tail))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "data")
    args = parser.parse_args()
    tables = analyse(args.data)
    value = {row["product"]: row for row in tables["value"]}
    total = value[None]
    running = RUN_DAYS_PER_MONTH * DAY_RATE * COHORT_WEEKS * 12 / 52

    print(f"Contribution from opportunities started over {COHORT_WEEKS} weeks, one pack per paid line")
    for product, row in value.items():
        print(f"  {product or 'All products'}: EUR {row['reorder_contribution_eur']:,.0f} from {row['reordered']:,} "
              f"reorders, of which EUR {row['shortcut_contribution_eur']:,.0f} "
              f"({row['shortcut_contribution_eur'] / total['shortcut_contribution_eur']:.1%} of the card total) "
              f"through {row['adopted']:,} verified card purchases")

    gaps = tables["mobile_gap"]
    ceiling = sum(r["no_reorder"] * r["contribution_eur"] for r in gaps if r["initial_device"] == "Mobile")
    orders, gain, low, high = parity(gaps)
    print("\nMobile clicks without a verified card purchase")
    print(f"  no paid reorder by any route: EUR {ceiling:,.0f}")
    print(f"  desktop conversion within each product: +{orders:,.0f} verified purchases, EUR {gain:,.0f} "
          f"(sampling range EUR {low:,.0f} to {high:,.0f})")
    for product in sorted(p for p in value if p):
        subset = [r for r in gaps if r["product"] == product]
        print(f"    {product}: +{parity(subset)[0]:,.0f} purchases, EUR {parity(subset)[1]:,.0f}")
    trace, fix = TRACE_DAYS * DAY_RATE, FIX_DAYS * DAY_RATE
    print(f"  trace EUR {trace:,}, fix EUR {fix:,}")
    for share in (1, .5, .25):
        print(f"    {share:.0%} of the parity gain additional: EUR {share * gain:,.0f} per {COHORT_WEEKS} weeks, "
              f"fix paid back after {fix / (share * gain) * COHORT_WEEKS:,.0f} weeks")

    print(f"\nRunning the card: EUR {running:,.0f} per {COHORT_WEEKS} weeks")
    print(f"  covered if {running / total['shortcut_contribution_eur']:.1%} of the card's contribution is additional, "
          f"about {running / (total['shortcut_contribution_eur'] / total['adopted']):,.0f} orders at the average value")

    accounts = tables["accounts"][0]
    n, sd = accounts["accounts"], accounts["sd_contribution_eur"]
    print(f"\nHoldout test: {n:,} accounts, EUR {accounts['mean_contribution_eur']:.2f} contribution per account "
          f"(standard deviation EUR {sd:.2f}), {accounts['accounts_with_reorder'] / n:.1%} reordered")
    for label, arms in (("three equal groups", 3), ("card against no card only", 2)):
        difference = detectable(sd, n // arms)
        print(f"  {label}: {n // arms:,} accounts each, detects EUR {difference:.2f} per account or more, "
              f"EUR {difference * n:,.0f} across all accounts")
    print("  chance that three equal groups detect an effect of the card worth")
    for multiple in (1, 2, 4, 6):
        chance = power(sd, n // 3, multiple * running / n)
        print(f"    {multiple} x the running cost (EUR {multiple * running:,.0f}, "
              f"{multiple * running / total['shortcut_contribution_eur']:.1%} of the card's contribution): {chance:.0%}")
