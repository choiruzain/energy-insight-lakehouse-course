"""Chart of the 12 June 2025 price spike, drawn from the Silver table."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from session import LAKE, ROOT, start_spark


INK, SOFT, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 15, "text.color": INK})
spark = start_spark()
rows = (spark.read.format("delta").load(str(LAKE / "silver_price_demand"))
        .where("region = 'VIC1' AND market_day = '2025-06-12'").orderBy("interval_end").collect())
spark.stop()
d = {c: [r[c] for r in rows] for c in ("interval_end", "price", "demand_mw")}
peak = max(rows, key=lambda r: r["price"])

fig, (a, b) = plt.subplots(2, 1, figsize=(12, 12), sharex=True, height_ratios=[1.25, 1])
fig.subplots_adjust(left=0.1, right=0.95, top=0.83, bottom=0.11, hspace=0.28)
for ax, col, colour, title in [(a, "price", "#257de0", "Price ($ per MWh)"), (b, "demand_mw", "#f47230", "Demand (MW)")]:
    ax.plot(d["interval_end"], d[col], color=colour, lw=2)
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=12)
    ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False); ax.spines["bottom"].set_color("#bbbbbb")
    ax.tick_params(colors=SOFT, length=0)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
a.set_ylim(min(0, *d["price"]), 20000); b.set_ylim(0, 9000)
a.plot(peak["interval_end"], peak["price"], "o", ms=10, color="#257de0", mec="white", mew=2)
a.annotate(f"${peak['price']:,.0f} at {peak['interval_end']:%H:%M}", (peak["interval_end"], peak["price"]), xytext=(0, 13),
           textcoords="offset points", ha="center", fontsize=16, fontweight="bold")
b.xaxis.set_major_locator(mdates.HourLocator(byhour=range(0, 24, 4))); b.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
b.set_xlim(d["interval_end"][0], d["interval_end"][-1])
b.set_xlabel("Market time (UTC+10)", color=SOFT, labelpad=10)
fig.text(0.1, 0.94, f"Victorian electricity hit ${peak['price']:,.0f} per MWh", fontsize=28, fontweight="bold")
fig.text(0.1, 0.9, "12 June 2025, every 5 minutes", fontsize=19, color=SOFT)
fig.text(0.1, 0.025, "Source: AEMO aggregated price and demand data", fontsize=13, color=SOFT)
out = ROOT / "docs" / "images" / "spike-2025-06-12.png"
fig.savefig(out, dpi=150, facecolor="white"); print(out)
