"""Demo: không lộ tài khoản, không vẽ tương lai như thể đã biết, số khớp dự báo đăng ký trước."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
PAGE = ROOT / "demo/index.html"
need = pytest.mark.skipif(not PAGE.exists(), reason="chưa chạy make demo")


@pytest.fixture(scope="module")
def data():
    page = PAGE.read_text()
    return json.JSONDecoder().raw_decode(page[page.index("const D=") + 8 :])[0]


def test_template_is_offline_and_warns():
    page = (ROOT / "demo/template.html").read_text()
    assert not re.search(r'(?:src|href)="https?://|@import|fetch\(', page)
    assert "trọng tài độc lập chưa xác nhận" in page


@need
def test_posts_carry_no_link_mail_or_handle(data):
    assert not [x for _, x in data["posts"] if re.search(r"https?://|\w@\w+\.\w|(?:^|\s)@\w", x)]


@need
def test_evidence_side_matches_origin(data):
    for T, group in data["proof"].items():
        day = dict((str(a), b) for a, b in data["weeks"])[T]
        for refs in group.values():
            for k, after in refs:
                assert (data["posts"][k][0] >= day) == bool(after)


@need
def test_unripe_weeks_hide_the_outcome(data):
    for T, by in data["table"].items():
        for h, block in by.items():
            if block["state"] == "chưa":
                assert all(r[7] is None and r[8] is None for r in block["rows"]), (T, h)


@need
def test_matches_registered_forecast(data):
    path = ROOT / "reports/registered/2026-12-25_h28.json"
    rows = {(r["T"], r["narrative"]): r for r in json.loads(path.read_text())["rows"]}
    seen = 0
    for T, by in data["table"].items():
        for r in by["28"]["rows"]:
            if (known := rows.get((int(T), r[0]))) is not None:
                seen += 1
                assert abs(known["mean"] - r[2]) < 0.06
                assert [known["low80"], known["high80"]] == r[3:5]
                assert abs(known["top5"] - r[5]) < 0.04
    assert seen >= 30
