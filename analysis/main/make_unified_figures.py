"""Render the controlled five-seed success and return figures from the audited CSVs."""

import argparse
import csv
import math
from pathlib import Path


METHOD_COLORS = {"A": "#196298", "B": "#B64C24", "C": "#0C7C67", "D": "#77449E"}
RATES = (0.0, 0.05, 0.10, 0.20)
SEEDS = range(5)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def marker(x, y, method, color, radius=5):
    style = f'fill="white" stroke="{color}" stroke-width="2"'
    if method == "A":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" {style}/>'
    if method == "B":
        return (
            f'<rect x="{x-radius:.1f}" y="{y-radius:.1f}" '
            f'width="{2*radius}" height="{2*radius}" {style}/>'
        )
    if method == "C":
        vertices = [(x, y-radius-1), (x+radius+1, y), (x, y+radius+1), (x-radius-1, y)]
    else:
        vertices = [(x, y-radius-1), (x+radius+1, y+radius), (x-radius-1, y+radius)]
    points = " ".join(f"{px:.1f},{py:.1f}" for px, py in vertices)
    return f'<polygon points="{points}" {style}/>'


def render(path, title, axis, summary, seeds, mean_field, sd_field, seed_field, limits):
    left, top, right, bottom = 104, 89, 696, 355
    low, high, tick = limits

    def y(value):
        return bottom - (value - low) * (bottom - top) / (high - low)

    def x(rate):
        return left + 25 + rate / 0.20 * (right - left - 50)

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 465" width="760" height="465" role="img">',
        f"<title>{title}</title>",
        "<desc>Results across five training seeds and 100 matched episodes per seed and test rate. "
        "Small points show individual seeds. Error bars show one sample standard deviation across seeds.</desc>",
        '<rect width="760" height="465" fill="white"/>',
        '<g font-family="Arial,sans-serif" fill="#142338">',
        f'<text x="104" y="38" font-weight="bold" font-size="23">{title}</text>',
        '<text x="104" y="62" font-size="13" fill="#465565">'
        'Mean ± sample SD across five training seeds · 100 matched episodes per seed and rate</text>',
    ]
    for value in range(low, high + 1, tick):
        py = y(value)
        lines.extend([
            f'<path d="M{left} {py:.1f} H{right}" stroke="#dce3e9"/>',
            f'<text x="{left-12}" y="{py+4:.1f}" text-anchor="end" font-size="13">{value}</text>',
        ])
    for rate in RATES:
        px = x(rate)
        lines.extend([
            f'<path d="M{px:.1f} {bottom} v6" stroke="#33465a"/>',
            f'<text x="{px:.1f}" y="{bottom+24}" text-anchor="middle" font-size="14">{rate:.0%}</text>',
        ])
    lines.extend([
        f'<path d="M{left} {top} V{bottom} H{right}" fill="none" stroke="#33465a" stroke-width="1.3"/>',
        f'<text x="{(left+right)/2}" y="{bottom+47}" text-anchor="middle" font-size="15">'
        'Freeze-start probability per eligible step</text>',
        f'<text transform="translate(35 {(top+bottom)/2}) rotate(-90)" '
        f'text-anchor="middle" font-size="15">{axis}</text>',
    ])
    for index, (method, color) in enumerate(METHOD_COLORS.items()):
        offset = (index - 1.5) * 8
        means = []
        for rate in RATES:
            row = summary[method, rate]
            center = float(row[mean_field])
            deviation = float(row[sd_field])
            px = x(rate) + offset
            means.append((px, y(center)))
            upper, lower = y(min(high, center + deviation)), y(max(low, center - deviation))
            lines.append(
                f'<path d="M{px-3:.1f} {upper:.1f} h6 M{px:.1f} {upper:.1f} '
                f'V{lower:.1f} M{px-3:.1f} {lower:.1f} h6" stroke="{color}" opacity=".58" fill="none"/>'
            )
            for seed in SEEDS:
                py = y(float(seeds[method, rate, seed][seed_field]))
                px_seed = px + (seed - 2) * 2.3
                lines.append(
                    f'<circle cx="{px_seed:.1f}" cy="{py:.1f}" r="2" fill="{color}" opacity=".55"/>'
                )
        points = " ".join(f"{px:.1f},{py:.1f}" for px, py in means)
        lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.3"/>')
        lines.extend(marker(px, py, method, color) for px, py in means)
        legend_x = 150 + 125 * index
        lines.extend([
            f'<path d="M{legend_x-15} 434 h30" stroke="{color}" stroke-width="2"/>',
            marker(legend_x, 434, method, color),
            f'<text x="{legend_x+22}" y="439" font-size="14">Method {method}</text>',
        ])
    lines.extend(["</g>", "</svg>"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, help="Defaults to the archive report folder")
    args = parser.parse_args()
    evidence = args.archive / "evidence" / "seed_extension"
    output = args.output or args.archive / "report"
    summary = {(row["method"], float(row["p"])): row for row in read_csv(evidence / "five_seed_summary.csv")}
    seeds = {
        (row["method"], float(row["p"]), int(row["seed"])): row
        for row in read_csv(evidence / "five_seed_per_seed.csv")
    }
    cells = {(method, rate) for method in METHOD_COLORS for rate in RATES}
    if set(summary) != cells or set(seeds) != {(*key, seed) for key in cells for seed in SEEDS}:
        raise ValueError("Expected five controlled training seeds per method and rate")
    output.mkdir(parents=True, exist_ok=True)
    render(
        output / "figure_3_success.svg", "Task success: shared training recipe", "Success (%)",
        summary, seeds, "success_mean_pct", "success_sd_pp", "success_pct", (0, 100, 20),
    )
    returns = [
        float(row["return_mean"]) + sign * float(row["return_sd"])
        for row in summary.values() for sign in (-1, 1)
    ] + [float(row["team_return"]) for row in seeds.values()]
    low = 20 * math.floor(min(returns) / 20)
    high = max(low + 20, 20 * math.ceil(max(returns) / 20))
    render(
        output / "figure_4_return.svg", "Team return: shared training recipe", "Undiscounted team return",
        summary, seeds, "return_mean", "return_sd", "team_return", (low, high, 20),
    )


if __name__ == "__main__":
    main()
