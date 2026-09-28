# Kiểm chứng triển khai

- `E:/RecruitAI/.venv/Scripts/python -m pytest -q`: **14 passed in 14.57s**.
- `python -m compileall -q recruitai scripts`: exit 0.
- Flask-Migrate init/migrate/upgrade: thành công trên SQLite mới; revision `09349116b567`.
- `flask --app recruitai db check`: **No new upgrade operations detected.**
- HTTP GET `/` và `/jobs`: **200** từ Waitress thật trên loopback.
- Playwright Chromium chạy qua CSRF thực: đăng ký recruiter/candidate, đăng tin, upload DOCX tổng hợp, xác nhận hồ sơ, ứng tuyển, recruiter chuyển `interview`, đọc lại trạng thái. Không mock route/database/browser.
- Desktop 1440×1000; mobile 390×844; không tràn ngang; **console_errors: []**.
- Visual review phát hiện nút xem vị trí mobile bị xuống 3 dòng. Thêm assertion, chứng kiến fail, sửa CSS mobile; smoke chạy lại pass.
- Evidence: `docs/evidence/{desktop-home,desktop-review,desktop-application,mobile-application,mobile-jobs}.png`, `docs/evidence/smoke.json`.
- UI audit: 0/10 generic-design tells trong rubric đã dùng: không gradient/glass/fake metrics, không hero trong dashboard, không tile-grid trang trí. Chữ Segoe UI được chọn để hỗ trợ tiếng Việt native Windows.

## Ranh giới của bằng chứng
- AI unit/integration sử dụng network mock có chủ đích, missing-key path thật. **Chưa xác minh live combo API**; không tuyên bố kết quả AI thật.
- Bộ nhãn thực tế chưa có; chưa có kết quả thực nghiệm nghiên cứu.
- Không có công cụ delegate review trong subagent này; parent cần review độc lập trước khi tuyên bố đã review độc lập.
- Chưa triển khai production hardening, OCR, reset password/email, worker queue. Xem README để biết giới hạn bảo mật/dữ liệu.
- Server đang chạy `http://127.0.0.1:5000`, Python PID **7952**; terminal session **proc_1ca102852a3e**, launcher PID **22612**. Parent nhận handoff để giữ server sống.
