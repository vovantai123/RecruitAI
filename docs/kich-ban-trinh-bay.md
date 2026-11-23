# Kịch bản trình bày đồ án RecruitAI — thứ Hai

> Nguyên tắc: **đơn giản, nhanh, không tạo dữ liệu mới lúc trình bày** — mọi thứ đã có sẵn trong database demo. Chỉ click theo kịch bản dưới đây.

## 0. Chuẩn bị trước giờ bảo vệ (5 phút, tại nhà/trước phòng)

1. In `docs/deliverables/De_cuong_RecruitAI_dung_mau.pdf` (đề cương nộp hội đồng).
2. Double-click **`E:\RecruitAI\start_demo.bat`** → tự mở trình duyệt tại trang đăng nhập.
3. Đăng nhập nhà tuyển dụng: `demo.ntd@recruitai.vn` / mật khẩu `Demo!23456` → vào **Hàng đợi ứng viên** xác nhận thấy 5 đơn, 2 tin.
4. Ghi ra giấy 4 tài khoản demo (mục dưới) để tra cứu nhanh khi bị yêu cầu đổi vai.

**Việc duy nhất còn thiếu — làm trước thứ Hai nếu muốn demo AI chạy live:** key AI trong `.env` đã hết hạn (máy chủ trả 401). Lấy key mới từ dịch vụ `openai.clawcode.one`, dán vào `E:\RecruitAI\.env` dòng `OPENAI_API_KEY=sk-...`, khởi động lại `start_demo.bat`. Không có key thì phần trình bày AI dùng phương án dự phòng ở bước 4.

## 1. Mở màn — 30 giây

> "Em xây dựng hệ thống tuyển dụng thông minh: nhà tuyển dụng đăng tin có yêu cầu và trọng số, ứng viên tải CV, hệ thống dùng AI trích xuất kỹ năng – kinh nghiệm – học vấn – chứng chỉ, đối chiếu với JD, chấm điểm kèm **trích dẫn nguyên văn từ CV**, xếp hạng ứng viên. AI chỉ hỗ trợ, quyết định vẫn do con người."

Đưa đề cương cho hội đồng, mở web.

## 2. Nhà tuyển dụng — 1,5 phút

- Vào **Việc làm** → mở tin **"Junior AI Application Dev (…)" — FPT Securities**: nói "JD này lấy nguyên văn từ ITviec, hệ thống cho phép định nghĩa từng yêu cầu bắt buộc/ưu tiên kèm trọng số" (mở form Sửa để cho thấy 6 yêu cầu R1–R6 rồi thoát, **không bấm Lưu**).
- Vào **Hàng đợi ứng viên**: 3 đơn cho tin FPT + 2 đơn cho tin Data Analyst (Giao Hàng Tiết Kiệm), xếp theo JD, điểm giảm dần.

## 3. Ứng viên — 1,5 phút

- Đăng xuất → đăng nhập `demo.uv1@recruitai.vn` (`Demo!23456`) — Nguyễn Thị Mai.
- Mở **CV của tôi**: CV là file DOCX thật, 5 mục chuyên môn (kỹ năng, kinh nghiệm, học vấn, dự án, chứng chỉ) đã **xác nhận**; nhấn tải xuống để cho thấy file thật.
- Mở **Đơn ứng tuyển của bạn**: đơn đã nộp vào tin FPT, lưu **snapshot** — "sửa CV sau này không thay đổi đơn đã nộp".

## 4. Điểm AI + tìm kiếm — 1,5 phút

Quay lại tài khoản nhà tuyển dụng, vào **Hàng đợi ứng viên**:

- **Hàng đợi đã có sẵn kết quả AI** (đã chạy và lưu trong database từ trước — hiển thị cả khi không có mạng/key): chỉ vào **khoảng điểm** (vd. 45–100/100) — "mọi mục CV không có bằng chứng được ghi là *unknown*, hệ thống tạo khoảng điểm thay vì bịa số"; mở 1 đơn để thấy **bằng chứng là câu trích nguyên văn trong CV** kèm lý do tiếng Việt.
- **Chạy live (tùy chọn, key mới đã cấu hình)**: bấm **Phân tích AI** trên 1 đơn, chờ vài chục giây, kết quả mới thay thế hiển thị — "mỗi lần phân tích lưu model, prompt version, snapshot JD/CV và thời gian UTC".
- Gõ **"LangChain"** vào ô **Tìm ứng viên** → chỉ còn Nguyễn Thị Mai — "tìm được theo cả nội dung CV, không chỉ tên".
- Bấm **Mời phỏng vấn** cho 1 đơn → "quyết định cuối cùng luôn do nhà tuyển dụng".

## 5. Kết — 15 giây

> "Toàn bộ có 42 kiểm thử tự động chạy qua; mã nguồn, đề cương và bằng chứng kiểm chứng nằm trong thư mục đồ án."

## Tài khoản demo (mật khẩu chung `Demo!23456`)

| Vai trò | Email |
|---|---|
| Nhà tuyển dụng | `demo.ntd@recruitai.vn` |
| Ứng viên 1 — Nguyễn Thị Mai (Python/LangChain) | `demo.uv1@recruitai.vn` |
| Ứng viên 2 — Trần Quốc Bảo (React, khớp thấp) | `demo.uv2@recruitai.vn` |
| Ứng viên 3 — Lê Phương Anh (Python/Power BI) | `demo.uv3@recruitai.vn` |

## Trả lời nhanh câu hỏi hay gặp

- **"AI ở đâu, model gì?"** — Gọi API tương thích OpenAI, model `combo`; kết quả bắt buộc kèm trích dẫn nguyên văn, hệ thống **kiểm tra lại** trích dẫn đó có thật trong CV hay không trước khi lưu.
- **"Có lộ thông tin cá nhân cho AI không?"** — Có sự đồng ý tường minh của ứng viên; hệ thống **tự động ẩn** email, số điện thoại, liên kết, họ tên/địa chỉ trước khi gửi.
- **"Sao không tự động loại ứng viên điểm thấp?"** — Thiết kế human-in-the-loop: AI không ra quyết định tuyển dụng.
- **"Điểm khác biệt so với so khớp từ khóa?"** — Có **baseline TF-IDF/cosine** hiển thị cạnh điểm AI để so sánh, và chứng cứ trích dẫn được kiểm tra nguồn gốc.
- **"Dữ liệu đâu?"** — 2 tin đăng thật từ ITviec (FPT Securities, Giao Hàng Tiết Kiệm); CV là hồ sơ tổng hợp viết bám JD thật, không dùng dữ liệu người thật vì quyền riêng tư.
