"""Fig. 2. Four-layer FCD diagnostic workflow diagram.

The diagram is generated entirely with matplotlib patches so it is reproducible
without PowerPoint/Illustrator. It formalizes the paper's logic:

Layer 1: Multi-source inputs.
Layer 2: Paired-scale harmonisation.
Layer 3: Diagnostic metrics and core formulas.
Layer 4: Engineering outputs.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from figure_config import OUT, set_style, save_figure


def box(ax, x, y, w, h, text, fs=9, lw=0.9, fc="white", weight="normal"):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.015",
                           facecolor=fc, edgecolor="black", linewidth=lw)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            fontweight=weight, linespacing=1.15)
    return patch


def arrow(ax, x1, y1, x2, y2, lw=0.9, style="-|>"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=12, linewidth=lw, color="black"))


def main() -> None:
    set_style(10)
    fig, ax = plt.subplots(figsize=(16, 8.0))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    rows = [0.77, 0.50, 0.25, 0.06]
    heights = [0.17, 0.20, 0.22, 0.15]
    layer_texts = [
        "Stage 1 /\nLayer 1:\nMulti-source\ninputs",
        "Stage 2 /\nLayer 2:\nPaired-scale\nharmonisation",
        "Stage 3 /\nLayer 3:\nDiagnostic\nmetrics",
        "Stage 4 /\nLayer 4:\nEngineering\noutputs",
    ]
    for y, h, txt in zip(rows, heights, layer_texts):
        box(ax, 0.02, y, 0.11, h, txt, fs=11, weight="bold")
        box(ax, 0.13, y, 0.84, h, "", fs=1)

    # Stage 1 inputs.
    inputs = [
        "TomTom\nannual\nindicators", "monthly\ncongestion\nseries", "AM / PM\npeak\nindicators",
        "24 × 7\nheatmap\nrecords", "OSM\nroad-network\ncontext", "background\nproxies", "PT / ITS\nproxies",
    ]
    x0, gap, w, h = 0.16, 0.016, 0.10, 0.11
    for i, txt in enumerate(inputs):
        box(ax, x0 + i * (w + gap), 0.80, w, h, txt, fs=10)
    arrow(ax, 0.50, 0.77, 0.50, 0.72)

    # Stage 2 harmonisation.
    box(ax, 0.15, 0.59, 0.11, 0.09, "City scale", fs=10, weight="bold")
    box(ax, 0.30, 0.59, 0.16, 0.09, "Metropolitan Area scale", fs=10, weight="bold")
    ax.annotate("", xy=(0.30, 0.635), xytext=(0.26, 0.635), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.plot([0.14, 0.47, 0.47, 0.14, 0.14], [0.55, 0.55, 0.70, 0.70, 0.55],
            color="black", lw=0.8, ls=(0, (4, 3)))
    ax.text(0.305, 0.555, "Paired reporting units", ha="center", va="bottom", fontsize=9)

    flow = [(0.50, "scale\npairing"), (0.59, "unit\nharmonisation"), (0.70, "source /\naccess-date\naudit"), (0.80, "path\ncorrection /\ncleaning")]
    for x, txt in flow:
        box(ax, x, 0.59, 0.08, 0.09, txt, fs=9)
    for x1, x2 in [(0.47, 0.50), (0.58, 0.59), (0.67, 0.70), (0.78, 0.80)]:
        arrow(ax, x1, 0.635, x2, 0.635)
    box(ax, 0.84, 0.53, 0.13, 0.20,
        "Seven study cities\n\nGeorge Town\nKota Bharu\nKuala Lumpur\nSeberang Perai\nJohor Bahru\nIpoh\nKajang",
        fs=9, weight="bold")
    arrow(ax, 0.50, 0.50, 0.50, 0.47)

    # Stage 3 metrics.
    ax.plot([0.43, 0.43], [0.27, 0.46], color="black", lw=0.8, ls=(0, (4, 3)))
    ax.text(0.26, 0.44, "A. Annual paired metrics", ha="center", fontsize=10, fontweight="bold")
    annual_boxes = [(0.15, "APD\n(Paired\nDifference)"), (0.22, "ND\n(Normalized\nDifference)"),
                    (0.29, "rank\nshift"), (0.36, "scale-adjusted\nburden\ncomparison")]
    for x, txt in annual_boxes:
        box(ax, x, 0.30, 0.065, 0.10, txt, fs=8)
    ax.text(0.61, 0.44, "B. Temporal metrics", ha="center", fontsize=10, fontweight="bold")
    temp_boxes = [(0.46, "PAI\n(Peak\nAsymmetry\nIndex)"), (0.54, "EDP\n(Evening\nDominance\nPenalty)"),
                  (0.62, "heatmap\nsignatures\n(24 × 7\npatterns)"), (0.70, "AM / PM\ncomparison")]
    for x, txt in temp_boxes:
        box(ax, x, 0.30, 0.07, 0.10, txt, fs=8)

    # Core formulas.
    formula = (
        "Core formulas\n\n"
        "ND = 2(City − Metropolitan Area) /\n"
        "     (City + Metropolitan Area) × 100\n\n"
        "PAI = (PM − AM) / mean(PM, AM)\n"
        "EDP = PM − AM\n"
        "──────────────────────────────\n"
        "Speed burden and distance-accessibility\n"
        "burden are direction-adjusted before\n"
        "standardisation."
    )
    box(ax, 0.76, 0.25, 0.21, 0.23, formula, fs=9, weight="bold")
    arrow(ax, 0.50, 0.25, 0.50, 0.21)

    # Stage 4 outputs.
    outputs = [(0.18, "scale\nsensitivity"), (0.37, "evening\npenalty"),
               (0.56, "regime\ntype"), (0.75, "intervention\npriority")]
    for x, txt in outputs:
        box(ax, x, 0.095, 0.13, 0.08, txt, fs=11)
    for x1, x2 in [(0.31, 0.37), (0.50, 0.56), (0.69, 0.75)]:
        arrow(ax, x1, 0.135, x2, 0.135)

    fig.savefig(OUT / "Fig2_diagnostic_framework.png", dpi=300)
    save_figure(fig, "Fig2_diagnostic_framework")
    plt.close(fig)
    print("Wrote Fig. 2 diagnostic framework.")


if __name__ == "__main__":
    main()
