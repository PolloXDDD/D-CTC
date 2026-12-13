"""Make both repository figures directly from P18 block estimates."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "series2" / "data"
INK = "#102B3D"
MUTED = "#496171"
TEAL = "#007870"
BLUE = "#385798"
LIGHT = "#D9E4E8"
SAND = "#A44324"


def make(es):
    def local(spanish, english):
        return spanish if es else english

    def number(v):
        s = f"{v:+.2f}".replace("-", "−")
        return s.replace(".", ",") if es else s

    rows = []
    for device, name, color, shape in [
        ("ibm_kingston", "p18-kingston", TEAL, "o"),
        ("ibm_marrakesh", "p18r-marrakesh", BLUE, "s"),
    ]:
        stored = json.loads((DATA / name / "analysis.json").read_text())
        rows.append((device, stored["stats"], color, shape))
    fig = plt.figure(figsize=(10.5, 4.95), facecolor="white")
    fig.text(
        0.055,
        0.91,
        local("Invertir los tres bits de salida", "Flipping all three output bits"),
        fontsize=19.5,
        weight="bold",
        color=INK,
    )
    fig.text(
        0.056,
        0.836,
        local(
            "Cambio en la probabilidad de mayoría de unos, en puntos porcentuales",
            "Change in probability of a majority of ones, in percentage points",
        ),
        fontsize=11,
        color=MUTED,
    )
    for i, (label, xlim, ticks, key) in enumerate(
        [
            (
                local("Lectura anterior", "Earlier record"),
                (-1.60, 1.60),
                [-1.5, -1, -0.5, 0, 0.5, 1, 1.5],
                "early_contrast",
            ),
            (
                local("Lectura final", "Final record"),
                (85.6, 89.6),
                [86, 87, 88, 89],
                "late_contrast",
            ),
        ]
    ):
        start = 0.055 + i * 0.485
        ax = fig.add_axes([start + 0.112, 0.345, 0.298, 0.323])
        ax.set_xlim(*xlim)
        ax.set_ylim(-0.55, 1.55)
        ax.set_yticks([1, 0], [r[0] for r in rows])
        labels = [f"{v:g}".replace("-", "−") for v in ticks]
        ax.set_xticks(ticks, [v.replace(".", ",") for v in labels] if es else labels)
        ax.tick_params(axis="both", colors=INK, labelsize=9.4, length=0, pad=7)
        ax.spines[:].set_visible(False)
        ax.spines["bottom"].set_visible(True)
        ax.spines["bottom"].set_color(LIGHT)
        ax.grid(axis="x", linewidth=0.7, color=LIGHT)
        if i == 0:
            ax.axvline(0, color=SAND, ls=(0, (3, 3)), lw=1.2)
        fig.text(start, 0.726, label, color=INK, fontsize=12.4, weight="bold")
        for y, (_, obs, col, marker) in enumerate(rows):
            t = obs[key]
            a, m, b = [100 * t[k] for k in ("lo", "mean", "hi")]
            ax.errorbar(
                m,
                1 - y,
                xerr=[[m - a], [b - m]],
                fmt=marker,
                ms=8,
                mec="white",
                mew=1.05,
                color=col,
                lw=2.05,
                capsize=5,
                capthick=1.4,
            )
            ax.text(
                m,
                1.18 - y,
                number(m),
                color=col,
                fontsize=10.6,
                weight="bold",
                ha="center",
            )
    fig.add_artist(
        plt.Line2D(
            [0.055, 0.948], [0.219, 0.219], transform=fig.transFigure, color=LIGHT, lw=1
        )
    )
    fig.text(
        0.055,
        0.142,
        local(
            "Ambos intervalos anteriores incluyen cero. La lectura final cambió en unos 88 puntos.",
            "Both earlier intervals include zero. The final record shifted by about 88 points.",
        ),
        color=INK,
        fontsize=11,
        weight="bold",
    )
    fig.text(
        0.055,
        0.071,
        local(
            "P18 y P18r  /  98 304 mediciones  /  Intervalos del 99 % por bloques  /  Escalas distintas en cada panel",
            "P18 and P18r  /  98,304 shots  /  99% block intervals  /  The two panels use different scales",
        ),
        color=MUTED,
        fontsize=9.2,
    )
    path = ROOT / "reports" / ("inversion-es.png" if es else "inversion-en.png")
    fig.savefig(path, dpi=135, metadata={"Software": "D-CTC analysis"})
    plt.close(fig)


if __name__ == "__main__":
    make(True)
    make(False)
