"""Hình của báo cáo và slide, đọc thẳng từ bảng đã có (không tính lại mô hình).

Dùng: python scripts/s9_figures.py   → reports/paper/figures/*.pdf
"""

import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

T = Path("reports/tables")
PAPER = Path("reports/paper/figures")
INK, SOFT, GRID = "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE = "#2a78d6", "#eb6834"
plt.rcParams |= {"font.family": "Arial", "pdf.fonttype": 42, "font.size": 9}


def bare(ax, axis: str) -> None:
    ax.grid(color=GRID, lw=0.6, axis=axis)
    ax.set_axisbelow(True)
    ax.tick_params(colors=SOFT, length=0)
    for side in ax.spines.values():
        side.set_visible(False)


def save(fig, name: str) -> None:
    fig.savefig(PAPER / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


def find(name: str, pattern: str) -> list[float]:
    """Các số bắt được ở lần khớp đầu tiên trong bảng; không thấy thì dừng."""
    m = re.search(pattern, (T / name).read_text().replace("\\|", "|"))
    assert m, (name, pattern)
    return [float(x) for x in m.groups()]


def volume(en: bool = False) -> None:
    rows = re.findall(
        r"^\| (20\d\d-\d\d) \| [\d,]+ \| ([\d,]+) \|", (T / "s2_data_quality.md").read_text(), re.M
    )
    y = [int(n.replace(",", "")) / 1000 for _, n in rows]
    names = [m for m, _ in rows]
    fig, ax = plt.subplots(figsize=(3.03, 1.9))
    bare(ax, "y")
    top = max(y) * 1.22
    marks = [("2023-04", "train"), ("2025-07", "val."), ("2026-01", "test")]
    for m, label in marks:
        i = names.index(m)
        ax.axvline(i - 0.5, color=SOFT, lw=0.8, ls=(0, (3, 3)))
        ax.text(i, top * 0.99, label, color=SOFT, va="top", fontsize=9)
    ax.plot(range(len(y)), y, color=BLUE, lw=1.8)
    ax.set(ylim=(0, top), xlim=(-0.5, len(y) - 0.5))
    ax.set_xticks(
        [names.index(f"20{k}-01") for k in (23, 24, 25, 26)], ["01/23", "01/24", "01/25", "01/26"]
    )
    ax.set_ylabel("Nghìn bài mỗi tháng" if not en else "Thousand posts/month", color=SOFT)
    ax.tick_params(axis="x", pad=6)
    save(fig, "volume" + ("_en" if en else ""))


def rulers(en: bool = False) -> None:
    num = r"([+-][\d.]+)%"
    gap = rf"\(?{num} đến {num}"
    same = [
        (
            "Bộ chính, 1.924 hàng",
            find("s6b_ruler.md", rf"\| 28 \| chính \|.*?\| \+16.3%[^|]*\| {num} {gap}"),
        ),
        (
            "Bộ chính, 379 hàng",
            find("s7_arbiter_test.md", rf"cùng hàng[\s\S]*?đủ so với hằng số \| {num} \| {gap}"),
        ),
        (
            "Rút gọn, mốc nhóm A",
            find("s7_halves_test.md", rf"A \(đầu vào\) \| B \| {num} {gap}"),
        ),
    ]
    other = [
        (
            "Rút gọn, mốc nhóm B",
            find("s7_halves_test.md", rf"B \(người khác\) \| B \| {num} {gap}"),
        ),
        ("Trọng tài đọc lại", find("s7_arbiter_test.md", rf"đủ so với hằng số \| {num} \| {gap}")),
        (
            "Bộ gán hai",
            find("s6b_ruler.md", rf"\| 28 \| cùng thước \|.*?\| -9.4%[^|]*\| {num} {gap}"),
        ),
    ]
    if en:
        same = [
            (k, v)
            for k, (_, v) in zip(
                [
                    "Main labeler, 1,924 rows",
                    "Main labeler, 379 arbiter rows",
                    "Reduced, base = group A",
                ],
                same,
                strict=True,
            )
        ]
        other = [
            (k, v)
            for k, (_, v) in zip(
                ["Reduced, base = group B", "Independent arbiter", "Second labeler"],
                other,
                strict=True,
            )
        ]
    fig, ax = plt.subplots(figsize=(3.03, 2.6))
    bare(ax, "x")
    ax.axvline(0, color=INK, lw=0.9)
    heads = (
        ("Mốc là số đầu vào", "Mốc đo riêng")
        if not en
        else ("Base = model input", "Base = separate count")
    )
    y, ticks = 0.0, []
    for head, rows, color, mark in ((heads[0], same, BLUE, "o"), (heads[1], other, ORANGE, "D")):
        ax.text(
            -0.02,
            y,
            head,
            transform=ax.get_yaxis_transform(),
            ha="right",
            va="center",
            color=INK,
            fontweight="bold",
            fontsize=9,
        )
        y += 1
        for name, (v, a, b) in rows:
            ax.plot([a, b], [y, y], color=color, lw=1.8, solid_capstyle="round")
            ax.plot(v, y, mark, color=color, ms=6, mec="white", mew=1)
            ax.text(
                max(b, 0) + 1.5,
                y,
                f"{v:+.1f}".replace(".", "." if en else ",").replace("-", "−"),
                va="center",
                color=INK,
                fontsize=9,
            )
            ticks.append((y, name))
            y += 1
        y += 0.3
    ax.set_yticks([t for t, _ in ticks], [n for _, n in ticks])
    ax.set(ylim=(y - 0.6, -0.6), xlim=(-17, 36))
    ax.set_xlabel(
        "Hơn hằng số (%)" if not en else "Error reduction over a constant forecast (%)",
        color=SOFT,
    )
    fig.subplots_adjust(left=0.5, right=0.98)  # nhãn nằm trong khổ hình, chữ không bị thu nhỏ
    save(fig, "rulers" + ("_en" if en else ""))


def rivals() -> None:
    """Hướng, h = 28: phần hơn từng đối thủ theo bộ gán chính (cho slide)."""
    names = {
        "tỉ lệ nền": "Tỉ lệ nền",
        "giữ nguyên": "Giữ nguyên",
        "trộn": "Trộn có hiệu chỉnh",
        "trộn + đặc trưng": "Trộn + đặc trưng",
        "không ngữ nghĩa": "Chính nó, bỏ ngữ nghĩa",
    }
    fig, ax = plt.subplots(figsize=(4.2, 2.0))
    bare(ax, "x")
    for y, key in enumerate(names):
        v, a, b = find(
            "s6b_v2_test.md",
            rf"hướng \| 28 [^\n]*đủ so với {re.escape(key)} \| \+([\d.]+)% "
            r"\| [^|]*\| \+([\d.]+)% đến \+([\d.]+)%",
        )
        color = ORANGE if key == "trộn" else BLUE
        ax.barh(y, v, height=0.55, color=color)
        ax.plot([a, b], [y, y], color=INK, lw=0.9)
        ax.text(b + 0.6, y, f"+{v}".replace(".", ","), va="center", color=INK)
    ax.set_yticks(range(5), names.values())
    ax.set(ylim=(4.6, -0.6), xlim=(0, 27))
    ax.set_xlabel("Sai số giảm được (%), 28 ngày, test 2026", color=SOFT)
    save(fig, "rivals")


def cases(en: bool = False) -> None:
    text = (T / "s7_system.md").read_text().replace("\\|", "|")
    names = {
        "đúng": "Đoán đúng: tăng năng suất",
        "báo động giả": "Báo động giả: mã không đáng tin",
        "bỏ sót": "Bỏ sót: gánh nặng bảo trì",
    }
    if en:
        names = {
            "đúng": "Hit: productivity gains",
            "báo động giả": "False alarm: unreliable code",
            "bỏ sót": "Miss: maintenance burden",
        }
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 1.9))
    for ax, (key, title) in zip(axes, names.items(), strict=True):
        line = next(x for x in text.splitlines() if x.startswith(f"| {key} |"))
        week = [int(x) for x in re.findall(r"\d+", line.split("|")[-3] + "," + line.split("|")[-2])]
        before, guess, after = re.search(r"(\d+) → ([\d.]+) → (\d+)", line).groups()
        assert len(week) == 8
        bare(ax, "y")
        ax.axvspan(3.5, 7.4, color="#eef4fc", lw=0)
        ax.plot(range(4), week[:4], color=SOFT, lw=1.8, marker="o", ms=4, clip_on=False, zorder=3)
        ax.plot(
            range(3, 8),
            week[3:],
            color=ORANGE,
            lw=1.8,
            marker="D",
            ms=4,
            markevery=range(1, 5),
            clip_on=False,
            zorder=3,
        )
        ax.plot(3, week[3], "o", color=SOFT, ms=4)
        ax.set(ylim=(0, max(week) * 1.45), xlim=(-0.4, 7.4))
        ax.set_title(title, loc="left", fontsize=9, color=INK)
        ax.set_xticks([0, 3, 4, 7], ["−4", "−1", "+1", "+4"])
        ax.text(
            3.6,
            max(week) * 1.43,
            f"{before} → forecast {guess}, actual {after}"
            if en
            else f"{before} → dự báo {guess.replace('.', ',')}, thật {after}",
            va="top",
            ha="center",
            fontsize=8 if en else 9,
            color=INK,
        )
        ax.set_xlabel("Weeks from forecast date" if en else "Tuần so với ngày dự báo", color=SOFT)
    axes[0].set_ylabel("Authors per week" if en else "Số người mỗi tuần", color=SOFT)
    fig.tight_layout(w_pad=1.2)
    save(fig, "cases" + ("_en" if en else ""))


if __name__ == "__main__":
    PAPER.mkdir(parents=True, exist_ok=True)
    for en in (False, True):
        volume(en)
        rulers(en)
        cases(en)
    rivals()
