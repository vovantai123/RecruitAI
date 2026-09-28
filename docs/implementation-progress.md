# Tiến độ triển khai

> Historical record. Current defense pass, requirements-v2 live outcome and regenerated documents: [defense-verification.md](defense-verification.md). Findings below describe their original run, not the current build.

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
- Sau handoff, parent đã chứng minh LIVE combo extraction và `scripts/smoke.py --live-ai` thành công trước sửa review (xem `docs/evidence/smoke.json`). Chưa có dataset nhãn thực.

## Phase 7 — proposal/UI alignment (current implementation)
- Read original Word proposal and historical UI audit/source; confirmed missing queue ranking, individual mandatory/preferred requirements, original recruiter downloads and evaluation protocol mismatch.
- RED queue ordering + download: 2 failures (chronological order / HTTP 404), then 2 passed. RED requirement contract missing module, job persistence missing attribute and integration missing provider payload; implemented strict contract, additive migration, snapshots, combo adapter and backend aggregation. Requirement/workflow suite: 11 passed.
- RED protocol: Precision@5 was 0.6 instead of 0.4, fixed development baseline missing; implemented integer labels 0–3, >=2 positive, >=5 per group and development-only TF-IDF fitting.
- RED UI contract missing clear metric labels; added extraction states, full-width analysis, original download link, active nav and cards. Tests cover latest applicable/unknown/failed/stale ranking semantics, ownership and source/schema validation.
- Final full suite: **39 passed in 39.92s**. compileall recruitai/scripts/tests/migrations exit 0; git diff --check exit 0 (line-ending warnings only).
- Migration upgrade to `20260928_requirements` succeeded, db check no drift. SQLite backup: `E:/Hermes/cache/scratch/recruitai-before-requirements.db`. Compared all existing business rows and old job columns: unchanged; all six old jobs default []. Did not restart parent port 5000.
- New contract tests stub only provider boundary, never production AI results. No fresh live AI or browser capture; current templates verified through Flask client, not visually certified.
- Details, limitations and stale generated-document handoff: `docs/alignment-changes.md`. Skill normalization and overlapping-date union remain missing; JSON requirement editor is functional but technical. No embedding/data/research accuracy claims.

## Phase 6 — sửa ba lỗi review bằng regression TDD
- Snapshot JD: RED 1 failed với concurrent edit tại SQLAlchemy after_commit; deep-copy trước commit, dùng snapshot cho cả AI và score → GREEN 1 passed.
- Redaction năm: RED 3 failed / 9 passed; loại khoảng năm nghề nghiệp khỏi phone match, giữ redaction điện thoại → GREEN 12 passed.
- Redaction địa chỉ: RED 5 failed / 2 passed; redact value trước prefix, hỗ trợ nhãn thụt lề. Kiểm thử tại boundary extraction/baseline/assessment.
- Full suite cuối **30 passed in 24.39s**, compileall recruitai/scripts/tests exit 0, git diff --check exit 0 (cảnh báo line endings, không lỗi whitespace).
- Không chạy lại live AI/browser sau sửa; không dừng/restart server parent-owned port 5000, không đọc `.env`, không đưa evidence đang thay đổi vào commit sửa lỗi.
