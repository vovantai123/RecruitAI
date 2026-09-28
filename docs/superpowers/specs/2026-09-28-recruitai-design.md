# Thiết kế hệ thống RecruitAI

## Mục đích và tiêu chí hoàn thành
Xây dựng website đồ án bằng Python Flask: nhà tuyển dụng đăng vị trí, ứng viên nộp CV, hệ thống trích xuất hồ sơ và đánh giá mức phù hợp theo JD, nhà tuyển dụng xem bằng chứng và cập nhật trạng thái. Không chỉ làm giao diện minh họa. Ngôn ngữ giao diện là tiếng Việt; dữ liệu và kết quả được lưu thực trong cơ sở dữ liệu.

## Kiến trúc được đề xuất
Flask application factory và Blueprints; Jinja2 tạo HTML; CSS và JavaScript cung cấp giao diện responsive. SQLAlchemy cùng Flask-Migrate quản lý dữ liệu; SQLite cho local, cấu hình DATABASE_URL cho PostgreSQL. Flask-Login quản lý phiên, Flask-WTF bảo vệ CSRF, Werkzeug băm mật khẩu. Waitress phục vụ bản local không bật debug.

Phân tách mô-đun auth, jobs, candidates, recruitment, admin; services/documents.py đọc tài liệu, services/ai.py giao tiếp nhà cung cấp, services/scoring.py tổng hợp điểm. Không dùng React hoặc FastAPI trong bản này.

## Tích hợp AI theo yêu cầu người dùng
Base URL: https://openai.clawcode.one/v1
Model ID: combo
Dùng giao thức chat completions tương thích OpenAI, xác minh bằng lời gọi dữ liệu tổng hợp trước khi dùng CV thật. Không giả định endpoint hoặc model hoạt động khi chưa kiểm tra. API key chỉ đọc từ biến môi trường hoặc .env bị gitignore; không đưa vào frontend, log, báo cáo lỗi hay tài liệu. Không lưu khóa vào thiết kế này.

Gọi API phía server, timeout hữu hạn, kiểm tra trạng thái HTTP và cấu trúc phản hồi JSON; thất bại phải hiện thông báo và cho thử lại, không tạo điểm giả. Không âm thầm chuyển sang mô hình khác. Chỉ retry giới hạn với lỗi tạm thời; không retry vô hạn lỗi xác thực. Nội dung CV/JD là dữ liệu không tin cậy, không phải chỉ thị; không cho mô hình thực thi công cụ hay truy cập mạng.

Ứng viên phải được thông báo việc nội dung chuyên môn được gửi đến nhà cung cấp AI và xác nhận trước khi phân tích. Loại thông tin liên hệ nhận diện được khỏi payload chấm điểm; không hứa bảo đảm ẩn danh hoàn toàn. Dữ liệu kiểm thử API ban đầu là hồ sơ tổng hợp gắn nhãn rõ.

## Vai trò và các màn hình
- Công khai: trang giới thiệu, danh sách việc làm, tìm kiếm/lọc và chi tiết JD.
- Ứng viên: đăng ký/đăng nhập, dashboard, quản lý CV PDF/DOCX, xem và sửa thông tin trích xuất, ứng tuyển, xem lịch sử và trạng thái, xóa hồ sơ theo ràng buộc dữ liệu.
- Nhà tuyển dụng: dashboard, tạo/sửa/đóng tin thuộc quyền sở hữu, cấu hình tiêu chí và trọng số, danh sách ứng tuyển theo vị trí, phân tích và xem kết quả, cập nhật trạng thái.
- Quản trị: tạo qua lệnh CLI, không cho tự chọn quyền admin khi đăng ký; quản lý trạng thái tài khoản và tin tuyển dụng, danh mục kỹ năng, nhật ký hoạt động. Nhà tuyển dụng không xem hồ sơ của doanh nghiệp khác.

Giao diện nền sáng, sidebar cho dashboard, màu nhấn xanh, bảng và thẻ rõ ràng; trạng thái trống, đang xử lý, lỗi và thành công có nội dung thật. Không hiển thị biểu đồ/số liệu giả. Dữ liệu demo nếu dùng được đánh dấu là mô phỏng.

## Luồng CV và đối sánh
1. Kiểm tra quyền, CSRF, phần mở rộng và khả năng đọc tệp; giới hạn 10 MB. Lưu bằng tên ngẫu nhiên ngoài static. Từ chối PDF khóa, PDF ảnh không có văn bản, DOCX lỗi và tài liệu quá lớn sau giải nén.
2. Trích văn bản từ PDF/DOCX, giới hạn lượng nội dung gửi API; không âm thầm cắt bỏ phần còn lại mà không báo người dùng.
3. Trích xuất có cấu trúc: kỹ năng, học vấn, kinh nghiệm, dự án, chứng chỉ, kèm bằng chứng. Thiếu thông tin trả về null hoặc danh sách trống, không bịa dữ liệu. Người dùng xem và sửa trước khi sử dụng.
4. Ghi đơn ứng tuyển gắn với phiên bản CV; ngăn nộp trùng cùng vị trí. Vị trí đã đóng không nhận đơn mới.
5. Đánh giá theo tiêu chí kỹ năng, kinh nghiệm, học vấn/chứng chỉ nếu áp dụng và nội dung chuyên môn. AI trả về nhận định có bằng chứng; backend kiểm tra schema, khoảng điểm, tiêu chí hợp lệ và tính tổng trọng số. Không dùng tên, ảnh, tuổi, giới tính, dân tộc hoặc suy luận tính cách để chấm.
6. Hiển thị điểm thành phần, bằng chứng, điểm mạnh, thiếu hụt và mục chưa đủ dữ liệu. Dữ liệu chưa biết được thể hiện bằng khoảng điểm, không tự động coi là không đạt. Không xem điểm là xác suất được tuyển, không tự động từ chối ứng viên.
7. Lưu snapshot JD, CV, tiêu chí, phiên bản prompt, model, thời gian và trạng thái phân tích để truy vết. Khi JD thay đổi, kết quả cũ vẫn gắn với phiên bản cũ và được đánh dấu cần đánh giá lại.

## Dữ liệu chính
User (role, mật khẩu băm, trạng thái); Job (owner, JD, trạng thái, tiêu chí); Resume (owner, vị trí tệp, văn bản, dữ liệu xác nhận, phiên bản); Application (job, candidate, resume snapshot, trạng thái); Analysis (application, snapshots, model, schema version, kết quả, lỗi đã làm sạch); Skill; AuditEvent. Ràng buộc sở hữu được kiểm tra tại server ở mọi endpoint tải/xem/sửa.

## Đánh giá và phạm vi đồ án
Có baseline TF–IDF/cosine chạy trên cùng cặp CV–JD và script đánh giá tập gán nhãn: Precision/Recall/F1 cho trích xuất, nDCG@5/Precision@5 cho xếp hạng. Không tự tạo kết quả thực nghiệm để điền báo cáo; khi chưa có tập nhãn phải báo chưa đánh giá. Quy mô dữ liệu trong đề cương là mục tiêu thu thập, không phải dữ liệu đã có.

Ngoài phạm vi bản đầu: OCR, thanh toán, video interview, email gửi thật, xác thực kinh nghiệm, triển khai production công khai. Không bỏ qua luồng tuyển dụng cốt lõi để thay bằng các chức năng phụ này.

## Kiểm thử nghiệm thu
- Unit: đọc tài liệu, schema AI, trọng số/điểm, dữ liệu thiếu và baseline.
- Integration: auth, CSRF, quyền sở hữu, upload xấu/quá lớn, tin đóng, đơn trùng, lỗi API, snapshot và cập nhật trạng thái.
- End-to-end: tạo nhà tuyển dụng và ứng viên thử nghiệm, đăng JD, nộp CV tổng hợp, gọi API thật model combo, xem kết quả và đổi trạng thái. Không dùng mock để tuyên bố API thật hoạt động.
- Kiểm tra giao diện bằng trình duyệt ở desktop/mobile, chụp trạng thái chính và kiểm tra lỗi console.
- Bàn giao mã nguồn, requirements, .env.example không có khóa, migrations, README, lệnh chạy, bộ kiểm thử và URL local đang chạy.

## Những điểm cần xác nhận khi duyệt
Thiết kế này dùng API combo thay cho AI local, Jinja2 thay React và SQLite cho bản chạy máy cá nhân. Các thay đổi công nghệ cần được phản ánh lại trong đề cương sau khi bản chạy được kiểm chứng. Đây là thiết kế để duyệt, chưa phải báo cáo đã triển khai.
