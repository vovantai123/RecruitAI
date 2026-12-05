# RecruitAI

Website đồ án Flask/Jinja2 tiếng Việt, chạy local bằng Waitress.

## Chạy trên Windows / Python 3.11

```bat
cd /d <thư mục mã nguồn RecruitAI>
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m flask --app recruitai db upgrade
.venv\Scripts\python run.py
```

Hoặc mở `start.bat` (hoặc `start_demo.bat` để tự mở trình duyệt khi trình bày) sau khi đã cài dependencies. URL: http://127.0.0.1:5000. Chỉ bind loopback; debug tắt. Biến `PORT` đổi cổng.

Tùy chọn tạo `.env` từ `.env.example`, không ghi đè `.env` đang có. `OPENAI_API_KEY` đọc phía server; API cố định `https://openai.clawcode.one/v1`, model chính xác `combo`. Không có key vẫn đăng ký, đăng tin, đọc CV, xác nhận thủ công, ứng tuyển và ra quyết định được. Các nút AI báo lỗi có kiểm soát, không tạo điểm giả. Khởi động lại server sau khi thay đổi biến môi trường.

`SECRET_KEY` nếu không cấu hình được sinh một lần trong `instance/.secret`. SQLite mặc định `instance/recruitai.db`; tùy chọn `DATABASE_URL` (PostgreSQL cần cài psycopg tương ứng). Không commit `.env`, `instance`, uploads, database, venv. Không dùng development config để triển khai công khai.

## Quy trình sử dụng
1. Đăng ký vai trò Nhà tuyển dụng; đăng nhập, tạo vị trí, JD và trọng số tổng 100.
2. Đăng xuất, đăng ký Ứng viên. Tải PDF/DOCX có văn bản (10 MB; nội dung 40.000 ký tự).
3. Kiểm tra văn bản; nhập các mục chuyên môn thủ công hoặc đồng ý trích xuất AI. Mọi trường trích xuất đều cần kiểm tra/xác nhận.
4. Chọn đồng ý AI nếu muốn nhà tuyển dụng đối chiếu bằng combo. Việc ứng tuyển thủ công không bắt buộc đồng ý AI.
5. Vào chi tiết việc làm, chọn CV đã xác nhận, gửi đơn. Mỗi người chỉ nộp một đơn/vị trí. Hồ sơ lưu snapshot, thay đổi CV sau này không sửa đơn cũ.
6. Nhà tuyển dụng mở hàng đợi, tìm kiếm ứng viên theo tên, email hoặc nội dung chuyên môn, xem bằng chứng, phân tích nếu có consent; đổi trạng thái và ghi chú. Không tự động loại ứng viên.
7. Lịch sử phân tích lưu model, prompt version, JD/CV, trọng số, thời gian UTC. Sửa JD làm đánh dấu kết quả cũ cần đánh giá lại.

## Quản trị
```bat
.venv\Scripts\python -m flask --app recruitai create-admin --email admin@example.com --name "Quản trị"
```
Lệnh hỏi mật khẩu ẩn và xác nhận; không có mật khẩu mặc định. Không cho đăng ký admin công khai. `/admin` quản lý tài khoản/tin/kỹ năng, xem 100 sự kiện gần nhất. Không khóa admin qua giao diện.

## Kiểm thử & nghiên cứu
```bat
.venv\Scripts\python -m pytest -q
.venv\Scripts\python scripts/evaluate.py path-to-labeled-data.json
```
Tests dùng SQLite cô lập và CV **tổng hợp**. Mock network chỉ dành kiểm thử lỗi/schema; không chứng minh API thật hoạt động. Baseline TF-IDF/cosine chạy cục bộ trên cùng cặp nội dung chuyên môn/JD và hiển thị riêng, không đánh đồng với AI.

Định dạng đánh giá: `{"extraction":[{"expected":["python"],"predicted":["python"]}],"ranking":[{"relevance":[3,1,0,2,0]}]}`. Relevance theo thứ tự hệ thống xếp hạng, 0–5; tính macro Precision/Recall/F1, nDCG@5, Precision@5 (mẫu số 5 kể cả danh sách ngắn). Không có dữ liệu gán nhãn thì script thoát mã 2 và báo chưa đánh giá. Các số trong test là fixture tổng hợp, không phải kết quả thực nghiệm.

Kiểm chứng trình duyệt với dữ liệu tổng hợp (tạo tài khoản/tin/đơn có nhãn mô phỏng):
```bat
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m playwright install chromium
.venv\Scripts\python scripts/smoke.py
```
Ảnh và báo cáo ghi vào `docs/evidence/`. `--live-ai` chỉ dùng khi key đã được cấu hình và muốn kiểm thử provider thật trên dữ liệu tổng hợp; script mặc định **không gọi API**.

## Bảo mật và giới hạn
- Flask-WTF CSRF mọi POST, password hash Werkzeug, ownership server-side, CV tên ngẫu nhiên ngoài static, tải xuống dạng attachment.
- PDF khóa/ảnh, DOCX hỏng/zip expansion >20 MB, văn bản quá dài đều bị từ chối. Không OCR; không quét malware chuyên dụng.
- Loại email/điện thoại/liên kết và danh tính nhận diện được trước gửi AI; **không bảo đảm ẩn danh hoàn toàn**. CV/JD không đáng tin được đóng gói thành dữ liệu, không tools. Prompt injection không thể được bảo đảm loại bỏ hoàn toàn; mọi kết quả phải được con người kiểm tra.
- Kiểm tra JSON, đúng tiêu chí, điểm hữu hạn 0–100 và bằng chứng nguyên văn. Thiếu dữ liệu tạo khoảng điểm; không coi là thất bại. Backend tính tổng. Timeout connect/read 10/90 giây; lỗi mạng hoặc JSON hỏng được tự gửi lại tối đa 3 lần (chờ 1 s, 2 s); kết quả sai cấu trúc bị từ chối ngay, không gửi lại.
- Một request AI chạy đồng bộ. Nếu server bị dừng giữa chừng bản ghi có thể còn `processing`; có thể gửi lần đánh giá mới. Chưa có worker queue/rate limiting/password reset/email.
- Không xóa CV đã gắn đơn để giữ truy vết. Yêu cầu xóa dữ liệu liên quan cần quản trị xử lý có chủ đích; chưa có workflow xóa toàn tài khoản.
- Chưa có bộ nhãn thực tế; không tuyên bố hiệu quả nghiên cứu. API live chỉ được xác nhận sau kiểm thử riêng có credential.

## Cấu trúc
`recruitai/{auth,jobs,candidates,recruitment,admin}.py` là Blueprints; `services/` chứa parser, adapter AI, scoring và baseline. `templates/` và `static/` là UI. `migrations/` quản lý schema. `tests/` kiểm thử hành vi; `docs/implementation-progress.md` lưu RED/GREEN.
