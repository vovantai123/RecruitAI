# Kiểm chứng triển khai

> Historical record. Current defense pass, requirements-v2 live outcome and regenerated documents: [defense-verification.md](defense-verification.md). Findings below describe their original run, not the current build.

- `E:/RecruitAI/.venv/Scripts/python -m pytest -q`: **30 passed in 24.39s** sau sửa review.
- `.venv/Scripts/python -m compileall -q recruitai scripts tests`: exit 0; `git diff --check`: exit 0 (chỉ cảnh báo Git LF/CRLF).
- Flask-Migrate init/migrate/upgrade: thành công trên SQLite mới; revision `09349116b567`.
- `flask --app recruitai db check`: **No new upgrade operations detected.**
- HTTP GET `/` và `/jobs`: **200** từ Waitress thật trên loopback.
- Playwright Chromium chạy qua CSRF thực: đăng ký recruiter/candidate, đăng tin, upload DOCX tổng hợp, xác nhận hồ sơ, ứng tuyển, recruiter chuyển `interview`, đọc lại trạng thái. Không mock route/database/browser.
- Desktop 1440×1000; mobile 390×844; không tràn ngang; **console_errors: []**.
- Visual review phát hiện nút xem vị trí mobile bị xuống 3 dòng. Thêm assertion, chứng kiến fail, sửa CSS mobile; smoke chạy lại pass.
- Evidence: `docs/evidence/{desktop-home,desktop-review,desktop-application,mobile-application,mobile-jobs}.png`, `docs/evidence/smoke.json`.
- UI audit: 0/10 generic-design tells trong rubric đã dùng: không gradient/glass/fake metrics, không hero trong dashboard, không tile-grid trang trí. Chữ Segoe UI được chọn để hỗ trợ tiếng Việt native Windows.

## Ranh giới của bằng chứng
- AI unit/integration sử dụng network mock có chủ đích, missing-key path thật. Parent đã xác minh **LIVE combo extraction** và chạy thành công `scripts/smoke.py --live-ai` trước các sửa review này; `docs/evidence/smoke.json` ghi `live_ai: true`, analysis được lưu và đọc lại. Không chạy lại provider/browser sau sửa trong lượt này.
- Bộ nhãn thực tế chưa có; chưa có kết quả thực nghiệm nghiên cứu.
- Không có công cụ delegate review trong subagent này; parent cần review độc lập trước khi tuyên bố đã review độc lập.
- Chưa triển khai production hardening, OCR, reset password/email, worker queue. Xem README để biết giới hạn bảo mật/dữ liệu.
- Server loopback 5000 do parent quản lý; lượt sửa này không dừng/khởi động lại server và không xác nhận PID hiện tại. Parent cần reload/restart có chủ đích để chạy mã mới.

## Regression review — RED → GREEN
- SQLAlchemy `after_commit` đổi JD từ 50/30/20 sang 0/100/0: RED 1 failed do payload dùng trọng số mới. Deep-copy JD trước commit; AI và server score chỉ dùng snapshot. GREEN xác minh snapshot v1, payload và điểm chính xác 58 dù Job đã thành v2.
- Khoảng năm nghề nghiệp/học vấn: RED 3 failed, 9 passed trong `test_ai.py`; giữ `2019 - 2024`, `2010 - 2014`, dạng không khoảng trắng và en dash, vẫn ẩn 5 dạng số điện thoại thông dụng. GREEN 12 passed.
- Địa chỉ ở đầu giá trị profile và nhãn thụt lề: RED 5 failed, 2 passed trong regression suite. Redact từng value trước prefix; nhãn chấp nhận whitespace đầu dòng. Kiểm tra payload assessment, baseline và extraction; địa chỉ biến mất, kinh nghiệm/học vấn và năm vẫn còn.
- Tổng 16 regression cases mới; full suite GREEN 30 passed. Không đọc/in `.env`; giữ nguyên evidence đang được parent cập nhật.
