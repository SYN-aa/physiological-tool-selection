"""Rebuild Figure 3 from the archived paired patient-bootstrap contrasts."""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

root = Path(__file__).resolve().parent
with (root / "paired.csv").open() as stream:
    policies = {r["reporting"]: r for r in csv.DictReader(stream) if r["right"] == "PPG"}
with (root / "component_contrasts.csv").open() as stream:
    parts = {r["contrast"]: r for r in csv.DictReader(stream)}
rows = [
    ("Strategy-specific cutoff", policies["own"], 4.6),
    ("Shared PPG cutoff", policies["common"], 3.6),
    ("Fusion score only", parts["fusion_only_minus_ppg"], 1.85),
    ("ECG quality gate only", parts["gate_only_minus_ppg"], .85),
    ("Fusion score and ECG gate", parts["both_minus_ppg"], -.15),
]
mpl.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif", "Arial"],
                     "font.size": 9, "pdf.fonttype": 42, "svg.fonttype": "none", "axes.linewidth": .7})
fig, ax = plt.subplots(figsize=(6.65, 2.88))
fig.subplots_adjust(left=.34, right=.975, bottom=.22, top=.93)
ax.set_xlim(-.0215, .006)
ax.set_ylim(-.6, 5.6)
ax.axvline(0, linewidth=.8, linestyle="--", color="#68717a")
for i, (label, r, y) in enumerate(rows):
    val, lo, hi = [float(r[k]) for k in ("difference", "low", "high")]
    ax.errorbar(val, y, xerr=[[val-lo], [hi-val]], fmt="D" if i<2 else "o",
                color="#1b4f72" if i<2 else "#394552", ms=4.5, lw=1.25, capsize=2.8)
ax.set_yticks([r[2] for r in rows], [r[0] for r in rows])
for y, label in [(5.4,"Reporting cutoff"), (2.65,"Components at the shared cutoff")]:
    ax.text(-.50,y,label,transform=ax.get_yaxis_transform(),va="center",fontweight="bold")
ax.set_xticks([-.020,-.015,-.010,-.005,0,.005])
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos: "0" if abs(x)<1e-8 else f"{x:.3f}"))
ax.set_xlabel("Difference in patient-mean loss relative to gated PPG")
ax.tick_params(axis="y",length=0,pad=5)
ax.spines[["top","right","left"]].set_visible(False)
fig.savefig(root.parent/"Figure_03.pdf",format="pdf")
extra = root / "exports"
extra.mkdir(exist_ok=True)
fig.savefig(extra / "Figure_03.svg")
fig.savefig(extra / "Figure_03.tiff", dpi=600)
plt.close(fig)
