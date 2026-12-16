"""Draws the charts for the Lake World paper from the published data.
Run from the repository root:  python3 analysis/make_figures.py
Writes PNG files to figures/. Uses data/run/turns.jsonl, data/position_record/tracks.pkl.gz,
analysis/stuck_class_out.json and data/run/world_defs.json. Descriptive only: no new numbers are computed
that are not already produced by the analysis scripts, except simple shares of turns."""
import json, ast, gzip, pickle, math, collections as C, pathlib
from datetime import datetime
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
OUT.mkdir(exist_ok=True)

INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK, "axes.edgecolor": GRID, "axes.linewidth": 0.8,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200,
                     "savefig.bbox": "tight", "savefig.pad_inches": 0.15})

# residents in maker pairs, smaller model first
ORDER = [1, 7, 2, 8, 3, 9, 4, 10, 5, 11, 6, 12]
PAIRS = [(1, 7), (2, 8), (3, 9), (4, 10), (5, 11), (6, 12)]
GROUPS = ["Walking", "Chat", "Building", "Fishing", "Picking up and throwing", "Other actions", "Unreadable reply"]
COL = dict(zip(GROUPS, ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#c4c4c4"]))
GROUP_OF = {"MoveTo": "Walking", "Chat": "Chat", "Raise": "Building", "Dig": "Building", "Place": "Building",
            "Plant": "Building", "Fish": "Fishing", "Pickup": "Picking up and throwing",
            "Throw": "Picking up and throwing", "Jump": "Other actions", "Stop": "Other actions", "Read": "Other actions"}


def load_turns():
    rows = []
    for line in open(ROOT / "data/run/turns.jsonl"):
        try:
            x = json.loads(line)
        except Exception:
            continue
        d = x.get("data")
        if isinstance(d, str):
            try:
                d = ast.literal_eval(d)
            except Exception:
                d = {}
        ok = str(x.get("parsed")).lower() == "true"
        a = x.get("action")
        if a == "semantic_memory":
            continue
        g = GROUP_OF.get(a) if (ok and a) else None
        rows.append(dict(r=int(x["name"].split()[1]), m=x["label"], t=datetime.fromisoformat(x["wall"]), a=a,
                         g=g or "Unreadable reply", d=d or {}))
    t0 = min(x["t"] for x in rows)
    for x in rows:
        x["h"] = (x["t"] - t0).total_seconds() / 3600
    return rows


T = load_turns()
MODEL = {x["r"]: x["m"] for x in T}
BY = C.defaultdict(list)
for x in T:
    BY[x["r"]].append(x)


def clean(ax, grid="x"):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)


def legend(fig, groups, y=-0.02, ncol=4):
    fig.legend(handles=[Patch(facecolor=COL[g], label=g) for g in groups], loc="lower center", ncol=ncol,
               frameon=False, bbox_to_anchor=(0.5, y), handlelength=1.2, handleheight=1.0, columnspacing=1.6)


# ---------- Figure: what each resident did ----------
def fig_actions():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ys = []
    for i, r in enumerate(ORDER):
        y = i + (i // 2) * 0.45
        ys.append(y)
        n = len(BY[r])
        cnt = C.Counter(x["g"] for x in BY[r])
        left = 0
        for g in GROUPS:
            w = 100 * cnt[g] / n
            if w > 0:
                ax.barh(y, w, left=left, height=0.72, color=COL[g], edgecolor="white", linewidth=1.2)
                if w >= 9:
                    ax.text(left + w / 2, y, "%d%%" % round(w), ha="center", va="center", fontsize=7.5,
                            color="white" if g in ("Walking", "Other actions") else INK)
            left += w
    ax.set_yticks(ys)
    ax.set_yticklabels([MODEL[r] for r in ORDER])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of the resident's turns")
    clean(ax)
    legend(fig, GROUPS, y=-0.1)
    fig.savefig(OUT / "fig_actions_by_resident.png")
    plt.close(fig)


# ---------- Figure: 30-hour timelines ----------
def fig_timelines():
    stuck = C.defaultdict(list)
    for r, a, b, cl, *_ in json.load(open(ROOT / "analysis/stuck_class_out.json")):
        stuck[r].append((a / 3600, b / 3600))
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    ys = []
    for i, r in enumerate(ORDER):
        y = i + (i // 2) * 0.35
        ys.append(y)
        for g in GROUPS:
            hs = [x["h"] for x in BY[r] if x["g"] == g]
            ax.vlines(hs, y - 0.30, y + 0.22, color=COL[g], linewidth=0.55)
        for a, b in stuck[r]:
            ax.hlines(y + 0.36, a, b, color=INK, linewidth=2.2)
    ax.set_yticks(ys)
    ax.set_yticklabels([MODEL[r] for r in ORDER])
    ax.invert_yaxis()
    ax.set_xlim(0, 30.3)
    ax.set_xticks(range(0, 31, 5))
    ax.set_xlabel("Hours into the run")
    clean(ax)
    h = [Patch(facecolor=COL[g], label=g) for g in GROUPS] + [Line2D([0], [0], color=INK, lw=2.2, label="Stuck")]
    fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.08),
               handlelength=1.2, columnspacing=1.6)
    fig.savefig(OUT / "fig_timelines.png")
    plt.close(fig)


# ---------- Figure: smaller against larger ----------
def share(r, groups):
    w = [x for x in BY[r] if x["g"] != "Unreadable reply"]
    return 100 * sum(1 for x in w if x["g"] in groups) / len(w)


def fig_pairs():
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True)
    for ax, (title, groups) in zip(axes, [("Chatting", ("Chat",)), ("Building", ("Building",))]):
        for i, (s, l) in enumerate(PAIRS):
            a, b = share(s, groups), share(l, groups)
            ax.plot([a, b], [i, i], color="#9ec5f4", linewidth=2, zorder=1)
            ax.scatter([a], [i], s=46, color="#9ec5f4", edgecolor="white", linewidth=1.2, zorder=2)
            ax.scatter([b], [i], s=46, color="#0c4f9e", edgecolor="white", linewidth=1.2, zorder=3)
        ax.set_title(title, loc="left", fontsize=9.5, color=INK, pad=8)
        ax.set_xlabel("Share of working turns")
        ax.xaxis.set_major_formatter(lambda v, p: "%d%%" % v)
        ax.set_xlim(left=-3)
        clean(ax)
    axes[0].set_yticks(range(6))
    axes[0].set_yticklabels(["%s to %s" % (MODEL[s], MODEL[l]) for s, l in PAIRS])
    axes[0].invert_yaxis()
    h = [Line2D([0], [0], marker="o", color="none", markerfacecolor="#9ec5f4", markersize=7, label="Smaller model"),
         Line2D([0], [0], marker="o", color="none", markerfacecolor="#0c4f9e", markersize=7, label="Larger model")]
    fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.1))
    fig.savefig(OUT / "fig_smaller_vs_larger.png")
    plt.close(fig)


# ---------- Figure: stuck time ----------
def fig_stuck():
    own, flat = C.Counter(), C.Counter()
    for r, a, b, cl, *_ in json.load(open(ROOT / "analysis/stuck_class_out.json")):
        (own if cl.startswith("own tile") else flat)[r] += (b - a) / 3600
    order = sorted(range(1, 13), key=lambda r: -(own[r] + flat[r]))
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    for i, r in enumerate(order):
        ax.barh(i, own[r], height=0.7, color="#257de0", edgecolor="white", linewidth=1.2)
        ax.barh(i, flat[r], left=own[r], height=0.7, color="#f47230", edgecolor="white", linewidth=1.2)
        tot = own[r] + flat[r]
        ax.text(tot + 0.3, i, ("%.1f h" % tot) if tot >= 0.05 else "none", va="center", fontsize=8, color=INK2)
    ax.set_yticks(range(12))
    ax.set_yticklabels([MODEL[r] for r in order])
    ax.invert_yaxis()
    ax.set_xlim(0, 31.5)
    ax.set_xticks(range(0, 31, 5))
    ax.set_xlabel("Hours stuck, out of 30.2 on the clock")
    clean(ax)
    fig.legend(handles=[Patch(facecolor="#257de0", label="In a ground tile that had been raised"),
                        Patch(facecolor="#f47230", label="On ground that was never raised")],
               loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.09), handlelength=1.2)
    fig.savefig(OUT / "fig_stuck_time.png")
    plt.close(fig)


# ---------- Figure: where each resident spent its time ----------
def fig_maps():
    st = pickle.load(gzip.open(ROOT / "data/position_record/tracks.pkl.gz", "rb"))
    TR = {int(k.replace("Resident", "")): v for k, v in st["tr"].items()}
    cmap = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#bcd8f8", "#6aa6ec", "#257de0", "#0b3d7e"])
    defs = json.load(open(ROOT / "data/run/world_defs.json"))
    GROUND = [(v["position"][0], v["position"][2], v["size"][0], v["size"][2]) for v in defs.values()
              if (v.get("render") or {}).get("role") == "Ground"]
    X0, X1, Z0, Z1 = -55, 55, -65, 65
    fig, axes = plt.subplots(2, 6, figsize=(7.4, 3.9))
    for ax, r in zip(axes.T.ravel(), ORDER):
        P = TR[r]
        x = np.array([p[1] for p in P])
        z = np.array([p[2] for p in P])
        Hh, _, _ = np.histogram2d(z, x, bins=[52, 44], range=[[Z0, Z1], [X0, X1]])
        share_ = Hh / Hh.sum()
        # the island's ground (five blocks) and the lake, from the world's object definitions
        for cx, cz, sx, sz in GROUND:
            ax.add_patch(plt.Rectangle((cx - sx / 2, cz - sz / 2), sx, sz, facecolor="#efefef", edgecolor="none", zorder=0))
        ax.add_patch(plt.Circle((0, 0), 12, facecolor="none", edgecolor="#b5b5b5", linewidth=0.7, zorder=3))
        v = np.sqrt(share_)
        v = np.ma.masked_where(share_ <= 0, np.maximum(v, 0.10))
        ax.imshow(v, origin="lower", extent=[X0, X1, Z0, Z1], cmap=cmap, vmin=0, vmax=0.5,
                  interpolation="nearest", aspect="equal", zorder=2)
        ax.set_xlim(X0, X1)
        ax.set_ylim(Z1, Z0)  # north (negative z) at the top
        ax.set_title(MODEL[r], fontsize=7.5, color=INK, pad=3)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(GRID)
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 0.5))
    cb = fig.colorbar(sm, ax=axes, orientation="horizontal", fraction=0.045, pad=0.05, aspect=40)
    cb.set_ticks([0, math.sqrt(0.01), math.sqrt(0.05), math.sqrt(0.25)])
    cb.set_ticklabels(["0%", "1%", "5%", "25%"])
    cb.set_label("Share of the run spent in each square (about 2.5 units across). Grey: the island. Circle: the lake.", fontsize=8)
    cb.outline.set_visible(False)
    fig.savefig(OUT / "fig_position_maps.png")
    plt.close(fig)


# ---------- Figure: the remote control and the television ----------
def fig_tv():
    obj = pickle.load(open(ROOT / "analysis/object_tracks.pkl", "rb"))["tr"]["TVScreen"]
    ons = [(a[0] / 3600, (b[0] - a[0]) / 3600) for a, b in zip(obj, obj[1:]) if a[3] > 0]

    def near(p):
        try:
            return p and len(p) >= 3 and abs(float(p[0]) - 40) <= 6 and abs(float(p[2]) + 43.5) <= 6
        except Exception:
            return False
    places = [x["h"] for x in T if x["a"] == "Place" and x["g"] == "Building" and near(x["d"].get("position"))]
    fig, ax = plt.subplots(figsize=(7.2, 2.3))
    ax.scatter(places, [1] * len(places), s=34, color="#257de0", alpha=0.55, edgecolor="white", linewidth=0.8, zorder=2)
    for h, _ in ons:
        ax.vlines(h, -0.32, 0.32, color="#f47230", linewidth=2.2, zorder=2)
    ax.axvline(ons[0][0], color=INK2, linewidth=0.8, linestyle=(0, (3, 3)), zorder=1)
    ax.text(ons[0][0] + 0.25, 1.62, "Screen first comes on, 9 h 48 min in", fontsize=8, color=INK2, va="center")
    ax.set_yticks([1, 0])
    ax.set_yticklabels(["Place action near\nthe television stand", "Television screen\ncomes on"])
    ax.set_ylim(-0.7, 1.95)
    ax.set_xlim(0, 30.3)
    ax.set_xticks(range(0, 31, 5))
    ax.set_xlabel("Hours into the run")
    clean(ax)
    fig.savefig(OUT / "fig_television.png")
    plt.close(fig)
    return len(places), len(ons)


if __name__ == "__main__":
    fig_actions()
    fig_timelines()
    fig_pairs()
    fig_stuck()
    fig_maps()
    print("television: place actions near stand, screen-on events:", fig_tv())
    for s, l in PAIRS:
        print(MODEL[s], "->", MODEL[l], "chat %.0f%% -> %.0f%%" % (share(s, ("Chat",)), share(l, ("Chat",))),
              "build %.0f%% -> %.0f%%" % (share(s, ("Building",)), share(l, ("Building",))))
