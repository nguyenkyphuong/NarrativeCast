"""Chỉnh tần suất của trọng tài mà chỉ dùng origin trước T → reports/tables/s10_shift_past.md

Luật đã khóa (07_arbiter.md) chỉnh bằng các origin khác, gồm cả origin sau T. Bảng này là phép
kiểm độ nhạy làm sau khi đã thấy kết quả; không thay số chính. Origin đầu không có quá khứ nên giữ nguyên.
"""

import sys

import numpy as np

sys.path.insert(0, "scripts")
import s7_arbiter_report as ar

from narrativecast.direction import run


class Jobs(Exception):
    """Mang các hàng chấm ra khỏi `report`, để hai bảng dùng đúng cùng dữ liệu."""


class Grab:
    def __init__(self, *_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def map(self, _, jobs):
        raise Jobs(jobs)


def past(p, label, main, week):
    """Như `shift` của S7 nhưng chỉ đếm nhãn ở các origin trước T."""
    out = np.empty_like(p)
    for T in np.unique(week):
        z, q = week < T, week == T
        a, b = (np.bincount(x[z], minlength=3) + 1 for x in (label, main))
        out[q] = p[q] * a / b
    return out / out.sum(1, keepdims=True)


def main():
    ar.ProcessPoolExecutor = Grab
    out = ["# S10 — Chỉnh tần suất trọng tài chỉ bằng quá khứ, h = 28", ""]
    out.append(__doc__.split("\n\n")[1])
    for stage in ("val", "test"):
        try:
            ar.report(stage)
        except Jobs as e:
            _, y, _, first, week, who, raw = e.args[0][0]
        flat = np.tile(np.bincount(y, minlength=3) / len(y), (len(y), 1))
        out += ["", ar.HEAD.format(f"{stage} ({len(y)} hàng)"), "|---|---|---|---|"]
        for name, how in (("mọi origin khác (luật)", ar.shift), ("chỉ origin trước", past)):
            e = {k: run.rps(how(raw[k], y, first, week), y) for k in ("đủ", "trộn")}
            e["hằng số"] = run.rps(flat, y)
            for b in ("hằng số", "trộn"):
                f = lambda i, a=e["đủ"], b=e[b]: 1 - a[i].sum() / b[i].sum()  # noqa: E731
                out.append(ar.line(f"{name}: đủ so với {b}", f, week, who))
    text = "\n".join(out) + "\n"
    open("reports/tables/s10_shift_past.md", "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
