"""Dark charts for the deck, drawn from the CSV files in results/."""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

REPO, OUT = sys.argv[1], sys.argv[2]
TXT, MUTED, GRID = "#F4F1FA", "#A9A1C4", "#4A4370"
YEL, LAV, RED, BLUE = "#F2C14E", "#B7A6E0", "#E2574C", "#5B8FD9"
for f in font_manager.findSystemFonts():
    if "Carlito" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Carlito", "font.size": 15, "text.color": TXT,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": TXT,
                     "axes.edgecolor": GRID, "savefig.transparent": True})


def clean(ax):
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


# 1. Night light alone vs chance (theme 1)
labels = ["Coin flip", "County mean darkness\n(dataset authors)", "Lit-pixel radiance drop\n(dataset authors)",
          "Share of unlit pixels\n(dataset authors)", "Night light only, ours\n(training storms)",
          "Night light only, ours\n(test storms)"]
vals = [0.5, 0.515, 0.559, 0.566, 0.563, 0.600]
cols = [GRID, LAV, LAV, LAV, YEL, YEL]
fig, ax = plt.subplots(figsize=(7.6, 4.6))
ax.barh(labels[::-1], vals[::-1], color=cols[::-1], height=0.62)
for i, v in enumerate(vals[::-1]):
    ax.text(v + 0.004, i, f"{v:.2f}", va="center", color=TXT, fontsize=15, fontweight="bold")
ax.set_xlim(0.45, 0.75)
ax.axvline(0.5, color=MUTED, ls=":", lw=1)
ax.axvline(0.707, color=RED, ls="--", lw=1.5)
ax.text(0.703, 5.45, "our model: 0.71", color=RED, ha="right", fontsize=13)
ax.set_xlabel("ROC AUC (0.5 = coin flip, 1 = perfect)")
clean(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/chart_nightlight.png", dpi=200)
plt.close(fig)

# 2. Cross-validated AUC of every model (theme 3)
cv = pd.read_csv(f"{REPO}/results/classifier_cv_summary.csv")
names = {"Night light only (no model)": "Night light only", "Storm-type lookup table": "Storm-type table",
         "Decision tree (depth 5)": "Decision tree"}
cv["name"] = cv["model"].replace(names)
cv = cv.sort_values("mean AUC")
base = {"Constant", "Night light only", "Storm-type table"}
fig, ax = plt.subplots(figsize=(7.6, 4.9))
ax.barh(cv["name"], cv["mean AUC"], color=[MUTED if n in base else (YEL if n == "Random forest" else LAV)
                                           for n in cv["name"]], height=0.62)
for i, v in enumerate(cv["mean AUC"]):
    ax.text(v + 0.004, i, f"{v:.2f}", va="center", fontsize=15, fontweight="bold")
ax.set_xlim(0.45, 0.76)
ax.set_xlabel("ROC AUC, 5-fold cross-validation split by storm (grey = simple rules)")
clean(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/chart_cv_auc.png", dpi=200)
plt.close(fig)

# 3. Recall per storm type (theme 3)
pk = pd.read_csv(f"{REPO}/results/classifier_per_kind.csv").set_index("kind")
kinds = [("severe_storm", "Severe storm"), ("tropical", "Tropical storm"), ("flood", "Flood"), ("snowstorm", "Snowstorm")]
rec = [pk.loc[k, "recall"] for k, _ in kinds]
fig, ax = plt.subplots(figsize=(7.0, 4.6))
ax.bar([n for _, n in kinds], rec, color=[YEL, YEL, RED, RED], width=0.6)
for i, v in enumerate(rec):
    ax.text(i, v + 0.02, f"{v:.2f}", ha="center", fontsize=17, fontweight="bold")
ax.set_ylim(0, 1.05)
ax.set_ylabel("Share of major outages found (recall)")
ax.tick_params(axis="x", colors=TXT, labelsize=15)
ax.yaxis.grid(True, color=GRID, lw=0.6)
ax.set_axisbelow(True)
clean(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/chart_recall_kind.png", dpi=200)
plt.close(fig)

# 4. Coverage of the 80% interval (theme 4)
iv = pd.read_csv(f"{REPO}/results/regression_intervals.csv").set_index("quantity")["value"].astype(float)
groups = [("All test counties", iv["coverage on test storms"]), ("Tropical storms", iv["coverage: tropical"]),
          ("Severe storms", iv["coverage: severe_storm"]), ("Floods", iv["coverage: flood"])]
fig, ax = plt.subplots(figsize=(6.4, 3.9))
ax.barh([g for g, _ in groups][::-1], [v for _, v in groups][::-1],
        color=[RED, YEL, YEL, YEL], height=0.6)
for i, (_, v) in enumerate(groups[::-1]):
    ax.text(v - 0.015, i, f"{v:.0%}", va="center", ha="right", fontsize=16, fontweight="bold", color="#1E1A2E")
ax.axvline(0.8, color=TXT, ls="--", lw=1.5)
ax.text(0.805, 3.42, "target 80%", fontsize=13, color=TXT)
ax.set_xlim(0.4, 0.92)
ax.set_xlabel("Share of true times inside the interval")
clean(ax)
fig.tight_layout()
fig.savefig(f"{OUT}/chart_coverage.png", dpi=200)
plt.close(fig)
print("charts ok")
