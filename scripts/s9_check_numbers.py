"""Kiểm số của báo cáo, slide và QA với docs/report_facts.md.

1. Mỗi "chuỗi trong nguồn" của report_facts phải còn nguyên trong tệp nguồn.
2. Mỗi con số trong bài phải có ở cột "Viết trong bài" (hoặc mục L), so sau khi đổi dấu phẩy
   thập phân, bỏ dấu chấm hàng nghìn. Số nguyên nhỏ, năm và ngày tháng được bỏ qua.

Dùng: python scripts/s9_check_numbers.py [tệp ...]   (mặc định: mọi sản phẩm của S9)
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
FACTS = ROOT / "docs/report_facts.md"
DEFAULT = [
    "reports/paper/report.tex",
    "reports/slides/slides.tex",
    "reports/slides/loi_noi.md",
    "reports/QA.md",
    "reports/paper/aiti.tex",
]
FREE = {7, 14, 28, 80, 95, 100}


def cells(line: str) -> list[str]:
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)[1:-1]]


def numbers(text: str, english: bool = False) -> list[str]:
    text = re.sub(r"(?m)^## \d+\.", " ", text)  # số thứ tự câu hỏi
    text = text.replace("−", "-").replace("–", " ")
    text = re.sub(r"\d{1,2}/\d{1,2}/\d{4}|\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}", " ", text)
    text = re.sub(r"(?<!\d)([0-3]?\d/(?:0\d|1[0-2]))(?![\d/])", " ", text)  # ngày/tháng
    if english:
        text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    else:
        text = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", text).replace("{,}", ",")
        text = re.sub(r"(?<=\d),(?=\d)", ".", text)
    return re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w])", text)


def strip_tex(text: str) -> str:
    text = text.split(r"\begin{document}")[-1]
    text = re.sub(r"(?<!\\)%.*", "", text)
    text = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", text, flags=re.S)
    text = re.sub(
        r"\\(?:cite\w*|ref|label|url|includegraphics|input|bibliography\w*)\*?(?:\[[^]]*\])*\{[^}]*\}",
        " ",
        text,
    )
    text = re.sub(
        r"\\(?:vspace|hspace|setlength|resizebox|begin|end|multicolumn|cmidrule|addlinespace)\*?(?:\([^)]*\))?(?:\[[^]]*\])?(?:\{[^{}]*\})+",
        " ",
        text,
    )
    text = re.sub(r"\\fontsize\{\d+\}\{\d+\}|p\{[\d.]+\\(?:text|column)width\}", " ", text)
    text = re.sub(r"\\href\{[^}]*\}", " ", text)
    return text.replace("{,}", ",").replace("\\,", "").replace("$", "").replace("\\%", "%")


def main() -> int:
    bad, allowed, rows = 0, set(), 0
    facts = FACTS.read_text()
    for line in facts.splitlines():
        c = cells(line) if line.startswith("|") else []
        if len(c) != 5 or not re.fullmatch(r"[A-L]\d+", c[0]):
            continue
        rows += 1
        allowed |= {float(x) for x in numbers(c[1] + " " + c[4])}
        if c[0].startswith("L"):
            continue
        source = (ROOT / c[2]).read_text().replace("\\|", "|")
        for want in c[3].split(" ;; "):
            if want.strip() not in source:
                bad += 1
                print(f"NGUỒN {c[0]}: không thấy «{want}» trong {c[2]}")
    print(f"{rows} dòng sự thật, {len(allowed)} giá trị")
    for name in sys.argv[1:] or DEFAULT:
        path = ROOT / name
        if not path.exists():
            print(f"(chưa có {name})")
            continue
        text = path.read_text()
        english = "% lang: en" in text
        text = (
            strip_tex(text) if path.suffix == ".tex" else re.sub(r"\]\([^)]*\)|`[^`]*`", " ", text)
        )
        seen = 0
        for i, line in enumerate(text.splitlines(), 1):
            for x in numbers(line, english):
                v, seen = float(x), seen + 1
                small = "." not in x and (v <= 12 or v in FREE or 1990 <= v <= 2030)
                if not small and v not in allowed:
                    bad += 1
                    print(f"{name}:{i}: {x} không có trong report_facts | {line.strip()[:110]}")
        print(f"{name}: đã soát {seen} số")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
