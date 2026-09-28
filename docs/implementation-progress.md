# Tiến độ triển khai

## Phase 1 — tài khoản và tin tuyển dụng
- Đã tạo môi trường E:/RecruitAI/.venv, cài dependency thật.
- TDD: `python -m pytest -q`: thiếu factory → 1 passed; thiếu model User → 2 passed; thiếu Job → 3 passed.
- Đăng ký/đăng nhập/hash/logout, vai trò, CRUD tin theo chủ sở hữu, tìm kiếm, tiêu chí trọng số; Jinja tiếng Việt responsive.

## Phase 2 — tài liệu (đang tiếp tục luồng ứng tuyển)
- TDD DOCX missing module → 4 passed; PDF/guards failed → parser triển khai, sửa fixture PDF thiếu font → 5 passed.
- Chặn PDF khóa/ảnh, DOCX lỗi/zip expansion, >40.000 ký tự, sai loại. Không âm thầm cắt.
- Chưa gọi API thật; không có kết quả AI giả.
- Luồng upload → xác nhận → ứng tuyển → quyết định: RED thiếu Resume/Application → GREEN 6 tests. CV riêng tư, snapshot bất biến, chống trùng và kiểm tra quyền.

## Phase 3 — AI và truy vết
- RED thiếu adapter/schema → GREEN 7 tests. RED scoring/redaction → GREEN 9 tests.
- RED thiếu Analysis → GREEN 10 tests: consent, missing key, snapshot, lịch sử, JD stale.
- API exact combo tại endpoint đã duyệt; timeout hữu hạn; schema, bằng chứng nguyên văn và tổng trọng số tính server-side. Không gọi thật khi chưa có key.
- Giao diện hiển thị lỗi/thử lại và khoảng điểm thiếu dữ liệu; không tự động loại ứng viên.

## Phase 4 — quản trị, baseline, migrations
- RED thiếu Skill/admin → GREEN 11 tests; RED baseline → GREEN 12 tests.
- Security/closed jobs và baseline UI: RED thiếu TF-IDF trong view → GREEN 14 tests.
- Migration 09349116b567 tạo đủ 7 bảng nghiệp vụ; upgrade DB mới và db check không drift.
- CLI tạo admin mật khẩu ẩn; khóa tài khoản/tin, kỹ năng, audit.

## Phase 5 — chạy thật và trình duyệt
- Waitress loopback 5000 hoạt động; GET / và /jobs HTTP 200.
- Playwright thực qua CSRF, tài khoản và dữ liệu tổng hợp; upload → xác nhận → ứng tuyển → quyết định đã lưu và đọc lại.
- Desktop/mobile screenshots lưu docs/evidence; console không lỗi. Phát hiện mobile CTA wrap, thêm assertion RED, sửa CSS, GREEN.
- Suite cuối: 14 passed; compileall và migration check pass.
- API live còn chờ parent cung cấp key/kiểm thử; chưa có dataset nhãn thực. Không tuyên bố các mục này đã hoàn thành.
