# S7 — Bảng chính: dự báo số tác giả tương lai

Mức giảm độ lệch Poisson; dương là tốt hơn. Ngoặc: KTC 95% khối 4 | khối 8 tuần. Test là mô tả (`docs/08_direction.md` §8).

| h | Giai đoạn | Tuần | So sánh | Giảm | KTC |
|---|---|---|---|---|---|
| 28 | train | 106 | giữ nguyên so với trộn | -23.0% | -28.1% đến -18.4% \| -28.0% đến -18.3% |
| 28 | train | 106 | C336 so với trộn | -2.3% | -5.1% đến +0.4% \| -5.4% đến +0.2% |
| 28 | train | 106 | V3 so với trộn | +3.9% | +0.3% đến +7.1% \| +0.7% đến +6.9% |
| 28 | train | 106 | V3 so với C336 | +6.0% | +2.3% đến +9.6% \| +2.3% đến +10.1% |
| 28 | validation | 22 | giữ nguyên so với trộn | -20.2% | -33.8% đến -6.4% \| -36.4% đến -4.5% |
| 28 | validation | 22 | C336 so với trộn | +8.8% | +6.5% đến +10.7% \| +6.7% đến +10.4% |
| 28 | validation | 22 | V3 so với trộn | +8.2% | +4.2% đến +11.6% \| +4.7% đến +11.0% |
| 28 | validation | 22 | V3 so với C336 | -0.6% | -3.0% đến +1.8% \| -2.5% đến +1.1% |
| 28 | test, nhãn chính | 47 | giữ nguyên so với trộn | -16.5% | -24.8% đến -8.4% \| -25.6% đến -7.7% |
| 28 | test, nhãn chính | 47 | C336 so với trộn | +15.2% | +11.3% đến +18.8% \| +11.1% đến +18.8% |
| 28 | test, nhãn chính | 47 | V3 so với trộn | +13.6% | +10.1% đến +16.8% \| +9.8% đến +16.6% |
| 28 | test, nhãn chính | 47 | V3 so với C336 | -1.9% | -3.8% đến +0.0% \| -3.7% đến +0.1% |
| 28 | test, nhãn thứ hai | 47 | giữ nguyên so với trộn | +5.9% | +2.6% đến +8.8% \| +2.4% đến +9.2% |
| 28 | test, nhãn thứ hai | 47 | C336 so với trộn | +6.8% | +4.9% đến +8.5% \| +4.4% đến +8.7% |
| 28 | test, nhãn thứ hai | 47 | V3 so với trộn | +8.9% | +7.0% đến +10.7% \| +6.7% đến +10.9% |
| 28 | test, nhãn thứ hai | 47 | V3 so với C336 | +2.2% | +1.4% đến +3.2% \| +1.4% đến +3.1% |
| 14 | train | 108 | giữ nguyên so với trộn | -15.4% | -19.1% đến -12.1% \| -19.0% đến -12.3% |
| 14 | train | 108 | C336 so với trộn | -2.3% | -4.7% đến -0.2% \| -5.4% đến +0.2% |
| 14 | train | 108 | V3 so với trộn | +1.2% | -1.4% đến +3.7% \| -1.5% đến +3.8% |
| 14 | train | 108 | V3 so với C336 | +3.5% | +0.7% đến +6.0% \| +0.7% đến +6.1% |
| 14 | validation | 24 | giữ nguyên so với trộn | -13.5% | -19.6% đến -7.2% \| -21.4% đến -6.2% |
| 14 | validation | 24 | C336 so với trộn | +6.3% | +3.9% đến +8.5% \| +4.4% đến +8.4% |
| 14 | validation | 24 | V3 so với trộn | +6.6% | +3.9% đến +8.8% \| +4.5% đến +8.5% |
| 14 | validation | 24 | V3 so với C336 | +0.3% | -1.5% đến +2.3% \| -1.9% đến +2.5% |
| 14 | test, nhãn chính | 49 | giữ nguyên so với trộn | -12.9% | -18.0% đến -8.1% \| -17.8% đến -8.2% |
| 14 | test, nhãn chính | 49 | C336 so với trộn | +8.7% | +6.1% đến +11.2% \| +6.2% đến +11.1% |
| 14 | test, nhãn chính | 49 | V3 so với trộn | +7.8% | +5.2% đến +10.2% \| +5.3% đến +10.2% |
| 14 | test, nhãn chính | 49 | V3 so với C336 | -1.0% | -2.7% đến +0.4% \| -2.5% đến +0.3% |
| 14 | test, nhãn thứ hai | 49 | giữ nguyên so với trộn | +5.0% | +2.3% đến +7.2% \| +2.1% đến +7.5% |
| 14 | test, nhãn thứ hai | 49 | C336 so với trộn | +5.7% | +4.2% đến +7.1% \| +4.0% đến +7.1% |
| 14 | test, nhãn thứ hai | 49 | V3 so với trộn | +7.4% | +5.8% đến +8.9% \| +5.9% đến +8.7% |
| 14 | test, nhãn thứ hai | 49 | V3 so với C336 | +1.8% | +0.6% đến +3.0% \| +0.5% đến +3.0% |
| 7 | train | 109 | giữ nguyên so với trộn | -10.9% | -13.8% đến -8.2% \| -14.0% đến -8.2% |
| 7 | train | 109 | C336 so với trộn | -3.1% | -4.8% đến -1.5% \| -5.1% đến -1.3% |
| 7 | train | 109 | V3 so với trộn | +0.0% | -2.4% đến +2.3% \| -2.3% đến +2.2% |
| 7 | train | 109 | V3 so với C336 | +3.0% | +1.1% đến +4.8% \| +1.2% đến +4.8% |
| 7 | validation | 25 | giữ nguyên so với trộn | -8.9% | -12.6% đến -5.4% \| -13.1% đến -4.7% |
| 7 | validation | 25 | C336 so với trộn | +2.3% | +1.2% đến +3.5% \| +1.1% đến +3.3% |
| 7 | validation | 25 | V3 so với trộn | +3.8% | +2.4% đến +5.2% \| +2.5% đến +4.9% |
| 7 | validation | 25 | V3 so với C336 | +1.5% | -0.1% đến +3.0% \| -0.2% đến +3.0% |
| 7 | test, nhãn chính | 50 | giữ nguyên so với trộn | -8.5% | -11.7% đến -5.3% \| -11.6% đến -5.4% |
| 7 | test, nhãn chính | 50 | C336 so với trộn | +4.4% | +2.6% đến +6.2% \| +2.6% đến +6.1% |
| 7 | test, nhãn chính | 50 | V3 so với trộn | +4.3% | +2.7% đến +5.9% \| +2.8% đến +5.8% |
| 7 | test, nhãn chính | 50 | V3 so với C336 | -0.0% | -1.1% đến +0.9% \| -1.1% đến +0.9% |
| 7 | test, nhãn thứ hai | 50 | giữ nguyên so với trộn | +4.6% | +2.1% đến +6.7% \| +1.9% đến +6.8% |
| 7 | test, nhãn thứ hai | 50 | C336 so với trộn | +4.8% | +3.3% đến +6.3% \| +2.9% đến +6.6% |
| 7 | test, nhãn thứ hai | 50 | V3 so với trộn | +6.4% | +5.2% đến +7.5% \| +5.1% đến +7.4% |
| 7 | test, nhãn thứ hai | 50 | V3 so với C336 | +1.6% | +0.4% đến +2.8% \| +0.4% đến +2.8% |
