"""Render the publication layout from the verified Figure 2 split-level CSV."""
import argparse
import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.ticker import FormatStrFormatter

WIDTH, HEIGHT = 180, 135
INK, MUTED, AXIS = "#274860", "#64748B", "#64748B"
MODELS = ("No-change", "Train-mean", "Additive", "Ridge")
COLORS = ("#9CA3AF", "#A48CA5", "#397EAA", "#248C8C")
SEEDS = (1027, 2027, 3027, 4027, 5027)
JITTER = (-0.18, -0.09, 0, 0.09, 0.18)
PANELS = (
    ("raw_pearson", "Raw-expression Pearson", (.970, 1.002), (.97, .98, .99, 1), "%.2f"),
    ("delta_pearson", "Control-referenced delta Pearson", (.50, 1), (.50, .75, 1), "%.2f"),
    ("centered_delta_pearson", "Training-mean-centred delta Pearson", (-.36, 1.02), (-.25, 0, .25, .50, .75, 1), "%.2f"),
    ("interaction_residual_rmse", "Interaction-residual RMSE", (0, .205), (0, .05, .10, .15, .20), "%.2f"),
)


def read_split_values(source):
    with source.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    indexed = {(int(row["seed"]), row["model"]): row for row in rows}
    expected = {(seed, model.lower()) for seed in SEEDS for model in MODELS}
    if set(indexed) != expected or len(rows) != len(expected):
        raise ValueError("Expected one row for each seed and model.")
    if any(int(row["n_test_pairs"]) != 26 for row in rows):
        raise ValueError("Expected 26 test pairs per split.")
    return {
        (metric, model): [
            None if (raw := indexed[seed, model.lower()][metric]) == "NA" else float(raw)
            for seed in SEEDS
        ]
        for metric, *_ in PANELS for model in MODELS
    }


def figure_text(fig, x, y, text, **style):
    return fig.text(x / WIDTH, 1 - y / HEIGHT, text, va="center", **style)


def experimental_design(fig):
    figure_text(fig, 6, 3.8, "Norman K562", fontsize=8.2, weight="bold")
    for x, count, label in [(6, "111,445", "Cells"), (29, "105", "Singles"), (50, "131", "Doubles")]:
        figure_text(fig, x, 9.9, count, fontsize=15.5, weight="bold")
        figure_text(fig, x, 14.5, label, fontsize=7.8, color=MUTED)
    arrow = FancyArrowPatch((.385, 1-9.9/HEIGHT), (.43, 1-9.9/HEIGHT), transform=fig.transFigure,
                            arrowstyle="->", mutation_scale=10, color=AXIS, lw=.85)
    fig.add_artist(arrow)
    start, bar_width = 79.2, 90
    x = start
    for count, label, color in [(79, "Train", COLORS[2]), (26, "Val.", COLORS[1]), (26, "Test", "#E58A52")]:
        width = bar_width * count / 131
        rect = Rectangle((x / WIDTH, 1 - 12.6 / HEIGHT), width / WIDTH, 5.4 / HEIGHT,
                         transform=fig.transFigure, facecolor=color, edgecolor="none")
        rect.set_gid(f"partition-{label.lower().rstrip('.')}")
        fig.add_artist(rect)
        figure_text(fig, x + width / 2, 9.9, f"{count} {label}", ha="center", color="white", fontsize=8)
        x += width
    figure_text(fig, start + bar_width / 2, 16.2, "Five partitions · All singles retained in training",
                ha="center", fontsize=7.8, color=MUTED)
    fig.add_artist(Line2D([6/WIDTH,174/WIDTH], [1-21/HEIGHT]*2,
                          transform=fig.transFigure, color="#CBD5E1", lw=.7))


def annotate_mean(ax, x, values, color, anchor=None):
    average = f"{mean(values):.3f}".replace("-", "−")
    anchor = max(values) if anchor is None else anchor
    ax.annotate(average, (x, anchor), xytext=(0, 4), textcoords="offset points",
                ha="center", va="bottom", weight="bold", fontsize=8.7, color=color)


def compare(ax, values, metric):
    additive, ridge = (values[metric, model] for model in MODELS[2:])
    change = mean(r - a for a, r in zip(additive, ridge))
    label = f"{change:+.3f}".replace("-", "−")
    ax.plot([2, 2, 3, 3], [1.085, 1.125, 1.125, 1.085], transform=ax.get_xaxis_transform(),
            clip_on=False, color=COLORS[3], lw=.85, solid_capstyle="butt", gid=f"{metric}-paired-comparison")
    ax.annotate(label, (2.5, 1.125), xycoords=ax.get_xaxis_transform(), xytext=(0, 3),
                textcoords="offset points", ha="center", va="bottom", fontsize=9.5,
                weight="bold", color=COLORS[3], annotation_clip=False)


def draw_panel(fig, panel, values):
    metric, title, limits, ticks, formatter = PANELS[panel]
    letter = "ABCD"[panel]
    x = (14.8, 103.7)[panel % 2]
    top = (31, 89)[panel // 2]
    title_y = (26, 78.2)[panel // 2]
    figure_text(fig, x - 8.8, title_y, letter, fontsize=13, weight="bold")
    figure_text(fig, x - 2.4, title_y, title, fontsize=9.2, weight="bold")
    ax = fig.add_axes([x / WIDTH, 1 - (top + 38) / HEIGHT, 67 / WIDTH, 38 / HEIGHT])
    ax.set_gid(f"panel-{letter}")
    ax.set(xlim=(-.5, 3.5), ylim=limits, xticks=range(4), yticks=ticks)
    ax.set_xticklabels(MODELS)
    ax.yaxis.set_major_formatter(FormatStrFormatter(formatter))
    ax.tick_params(length=0, pad=5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set(lw=.75, color=AXIS)
    if panel == 2:
        ax.axhline(0, lw=.7, color="#93A5BC", linestyle=(0, (3, 3)), zorder=1)
    for index, (model, color) in enumerate(zip(MODELS, COLORS)):
        scores = values[metric, model]
        if all(score is None for score in scores):
            ax.text(index, .09, "NA", ha="center", transform=ax.get_xaxis_transform(), color="#8C9CB2")
            continue
        prefix = f"{letter}-{model.lower()}"
        average = mean(scores)
        ax.plot([index - .22, index + .22], [average, average], color=color, lw=1.9,
                zorder=3, solid_capstyle="butt", gid=f"{prefix}-mean")
        for seed, offset, score in zip(SEEDS, JITTER, scores):
            ax.plot(index + offset, score, marker="o", markersize=4.25, markerfacecolor=color,
                    markeredgecolor="white", markeredgewidth=.32, alpha=1 if index == 0 else .9, linestyle="none", zorder=4,
                    gid=f"{prefix}-split-{seed}")
        if index in ((0,), (1,), (0, 2, 3), (2, 3))[panel]:
            annotate_mean(ax, index, scores, color, anchor=0 if panel == 2 and index == 0 else None)
    if panel >= 2:
        compare(ax, values, metric)


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=folder.parent / "figures" / "Figure2_final_source_data.csv")
    parser.add_argument("--output-dir", type=Path, default=folder.parent / "reproduced" / "figure2")
    args = parser.parse_args()
    values = read_split_values(args.source)
    plt.rcParams.update({"font.family": "Arial", "font.size": 8.2, "text.color": INK,
                         "xtick.color": INK, "ytick.color": INK, "svg.fonttype": "none",
                         "pdf.fonttype": 42})
    fig = plt.figure(figsize=(WIDTH / 25.4, HEIGHT / 25.4), facecolor="white")
    experimental_design(fig)
    for panel in range(4):
        draw_panel(fig, panel, values)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for format_name in ("svg", "pdf"):
        fig.savefig(args.output_dir / f"Figure2_submission.{format_name}")
    fig.savefig(args.output_dir / "Figure2_submission_600dpi.png", dpi=600)
    plt.close(fig)


if __name__ == "__main__":
    main()



