"""Render the report directly from the aggregated SQL results."""

from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter


INK, TEAL, PLUM, GREY = "#172F49", "#006C65", "#843A6B", "#40566A"


def canvas(title, subtitle, note):
    fig = Figure(figsize=(10.5, 5.1), facecolor="white")
    fig.text(.04, .90, title, weight="bold", color=INK, fontsize=16)
    fig.text(.04, .82, subtitle, color=GREY, fontsize=11)
    fig.text(.04, .05, note, color=GREY, fontsize=10)
    ax = fig.subplots()
    fig.subplots_adjust(left=.245, right=.945, top=.69, bottom=.20)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=9, labelsize=11, colors=INK)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="x", color="#DFE6EA")
    return fig, ax


def render(tables, folder):
    folder.mkdir(parents=True, exist_ok=True)
    timing = ["Earlier", "Around previous interval", "Later"]
    rows = {r["timing"]: r for r in tables["segments"] if r["timing"] and not r["product"]}
    fig, ax = canvas("How did reorder rates vary with the timing of the offer?",
                     "Share of eligible account-product pairs with a paid reorder within 14 days.",
                     "Timing compares days since the last order with the gap between the previous two orders.")
    ax.set_yticks([0, 1, 2], ["Earlier\nBelow 75%", "Around the prior gap\n75% to 125%", "Later\nAbove 125%"])
    ax.set_ylim(2.5, -.5)
    ax.set_xlim(0, max(r["reorder_pct"] for r in rows.values()) + 10)
    for key, offset, colour, label in [("reorder_pct", -.17, INK, "Any route"),
                                        ("adoption_pct", .17, TEAL, "Of which: verified Buy again")]:
        bars = ax.barh([i+offset for i in range(3)], [rows[k][key] for k in timing],
                       height=.28, label=label, color=colour)
        ax.bar_label(bars, fmt="%.1f%%", padding=5, color=colour, fontsize=11, weight="bold")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), frameon=False, ncol=2)
    fig.savefig(folder / "timing.png", dpi=150)

    products = [r for r in tables["segments"] if r["product"] and not r["timing"]]
    products.sort(key=lambda r: r["adoption_pct"], reverse=True)
    fig, ax = canvas("Does the shortcut matter more for some products?",
                     "The same verified purchases as a share of two different populations.",
                     "All routes include catalogue, saved list and card purchases. Neither rate measures additional sales.")
    ax.set_yticks(range(len(products)), [r["product"] for r in products])
    ax.set_ylim(len(products)-.45, -.55)
    ax.set_xlim(0, max(r["verified_share_of_reorders_pct"] for r in products)+9)
    for i, row in enumerate(products):
        left, right = row["adoption_pct"], row["verified_share_of_reorders_pct"]
        ax.hlines(i, left, right, color="#B6C9D4", linewidth=2)
        for value, colour, align, delta in [(left, TEAL, "right", -1.1), (right, PLUM, "left", 1.1)]:
            ax.plot(value, i, "o", ms=9, color=colour)
            ax.text(value+delta, i, f"{value:.1f}%", ha=align, va="center", fontsize=11, color=colour, weight="bold")
    ax.text(0, 1.05, "Of eligible pairs", color=TEAL, weight="bold", transform=ax.transAxes)
    ax.text(1, 1.05, "Of paid reorders", color=PLUM, weight="bold", ha="right", transform=ax.transAxes)
    fig.savefig(folder / "products.png", dpi=150)
