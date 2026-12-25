# Công cụ dùng được (kiểm trên máy ngày 25/12/2026)

Danh mục, không phải chỉ dẫn phải dùng cái nào. **Người dùng nói rõ: cần plugin, thư viện, công cụ hay quyền gì thì cứ nói, họ sẽ cấp.** Hỏi gọn một lần: tên, để làm gì, có tốn tiền không.

## AI
| Kênh | Cách gọi | Lưu ý |
|---|---|---|
| Subagent Claude | công cụ Agent: `general-purpose`, `Explore`, `Plan`, `runner` (lệnh dài), `leakage-auditor` (soát rò rỉ) | Người dùng cho dùng thoải mái. Context sạch, hợp để phản biện |
| GPT qua Codex CLI | `./scripts/ask_codex.sh <prompt.md>` | Ghim `gpt-6.2-astra`; **cấm GPT-6.3 Astra**. Hết hạn mức tới 20:37 ngày 25/12 |
| Gemini qua Antigravity | `AGY_MODEL=gemini-4-neon-high ./scripts/ask_agy.sh <prompt.md>`; xem model: `agy models` | Có tìm web. Kết quả ở `docs/external/<tên prompt>_agy.md`; đối số thứ hai là tên, **không phải đường dẫn**. Có lượt mất hơn 5 phút, nên chạy nền |
| ChatGPT, Gemini web, Gemini Deep Research, Google AI Studio | skill `/web-llm`, qua Chrome của người dùng | Deep Research chậm, gửi sớm. Không vượt CAPTCHA |

## Tìm tài liệu và dữ liệu
- WebSearch, subagent `web-fetch` (đọc trang), skill `deep-research`. Có thể dùng deep research của anti/gemini.
- MCP `context7` (tài liệu thư viện), `hf` (mô hình, dataset, bài báo trên Hugging Face).
- Trình duyệt: Claude in Chrome (Chrome của người dùng), Playwright.

## Tính toán
- Máy: Apple M4, 10 nhân, 16 GB, GPU `mps`, còn khoảng 62 GB đĩa; dùng chung nên đừng chiếm hết.
- Việc GPU từ 1 giờ: báo người dùng thuê (loại máy, số giờ, giá). Chạy qua ssh: `scripts/s4_ssh.sh`, `scripts/s7_rent.sh`. Colab: `colab --help`. Kaggle: `scripts/s4_kaggle.sh`, hàng chờ có thể rất lâu. Colab cli có luôn.

## Thư viện
- Có sẵn: torch 2.16, scikit-learn 1.10, lightgbm 4.7, tabpfn 10.5, chronos-forecasting 3.0, transformers 5.27, sentence-transformers 6.3, mlx, scipy, polars, pandas, matplotlib.
- Chưa có: statsmodels, xgboost, catboost, optuna, pymc, numpyro, shap, statsforecast, neuralforecast, darts, plotly, streamlit, gradio. Thêm bằng `uv add <gói>` để `uv.lock` khóa phiên bản.

## Skill hữu ích
`/delegate` (giao việc), `/web-llm`, `/handoff`, `/code-review`, `/simplify`, `dataviz` (đọc trước khi vẽ biểu đồ).

## Cần hỏi người dùng trước
Trả tiền, tạo tài khoản, đăng nhập, tải tệp từ nguồn ngoài, đẩy lên GitHub, đăng công khai. Không gửi dữ liệu cá nhân hay tên người dùng Hacker News ra dịch vụ ngoài.
