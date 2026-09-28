"""Current implementation narrative; plans remain explicit and unfulfilled."""
UPDATES={
'T07':('ĐÃ CÓ bộ nhập theo hàng: nội dung, bắt buộc/ưu tiên, trọng số, áp dụng, thêm/xóa. AI trả met/not_met/unknown theo ID; không tự tách JD, không tự loại.','static/app.js; services/requirements.py; tests/test_requirement_editor.py'),
'T08':('THAY ĐỔI: requirements-v2 tổng hợp trạng thái từng yêu cầu, loại mục không áp dụng và chuẩn hóa trọng số còn lại. Chưa có thành phần embedding/ngữ nghĩa riêng. requirements=[] giữ ba nhóm legacy.','services/requirements.py; services/scoring.py'),
'T09':('ĐÃ CÓ khoảng điểm: legacy nhận điểm nhóm; v2 ánh xạ met=1, not_met=0, unknown=[0,1]. Total=null khi còn trọng số chưa rõ. Trọng số chưa hiệu chỉnh; khoảng không phải khoảng tin cậy.','services/scoring.py; services/requirements.py'),
'T10':('ĐÃ CÓ kiểm tra trích dẫn CV/profile và nội dung yêu cầu JD cho requirements-v2; legacy chỉ CV. Chỉ xác minh chuỗi có trong nguồn, không xác minh ngữ nghĩa hay sự thật. Sửa tay chưa bị ràng buộc CV gốc.','services/requirements.py; services/ai.py'),
'T12':('ĐÃ CÓ xếp theo JD, điểm đầy đủ giảm dần, đồng điểm mã đơn tăng dần. Completed mới nhất khớp phiên bản JD/CV được dùng; failed sau không xóa kết quả tốt, unknown mới thay known cũ. Unknown/stale/absent không xếp hạng. Chưa đo chất lượng trên tập nhãn.','services/ranking.py; recruitment.py; tests/test_alignment.py'),
'T15':('ĐÃ CÓ baseline UI fit từng cặp và baseline nghiên cứu fit một lần development_corpus rồi transform test; hòa điểm candidate ID. Split và chống rò rỉ do người thực nghiệm bảo đảm. Chưa có kết quả so sánh.','services/baseline.py; scripts/evaluate.py'),
'T16':('ĐÃ SỬA: nhãn nguyên 0–3, positive>=2, k=5, nhóm >=5; nhóm ngắn bị từ chối. nDCG gain=2^r−1, log2 discount. Helper không chứng minh pool/nhãn/split hợp lệ.','services/baseline.py:ranking_metrics; tests/test_alignment.py'),
'T17':('MỘT PHẦN: extraction strip/casefold/set và macro; research baseline sinh ranking TF-IDF. Chưa báo cáo theo trường, chưa chạy phương pháp đề xuất cùng pool, chưa thực nghiệm/ablation, chưa có embedding.','services/baseline.py; scripts/evaluate.py'),
'T19':('MỘT PHẦN: chủ CV tải gốc; recruiter sở hữu JD tải CV của đơn nếu ownership resume/candidate khớp; tải thành công có audit. Chưa log mọi lượt xem, chưa xóa tài khoản/thu hồi consent lịch sử; CV có đơn bị chặn xóa.','recruitment.py:download; candidates.py; tests/test_alignment.py'),
'T22':('ĐÃ KIỂM TRA: 41 tests, compileall, migration drift sạch. Live requirements-v2 combo: quote validation, điểm lưu, unknown/stale, tải có quyền, desktop/mobile. Lần đầu lỗi JD quote; sửa prompt chứ không nới validator. Không là accuracy/production-ready.','docs/defense-verification.md; docs/evidence/defense/verification.json')}
PROPOSAL=[
('1. GIỚI THIỆU TỔNG QUAN',[
'CV và JD là dữ liệu để hỗ trợ sàng lọc ban đầu. RecruitAI tổ chức đọc tài liệu, xác nhận thông tin, đối chiếu yêu cầu và lưu căn cứ cho con người; không thay thế phỏng vấn hoặc quyết định tuyển dụng.',
'Sentence-BERT [1] và PhoBERT [2] là nghiên cứu liên quan, không phải mô hình đang chạy. Hiện thực dùng Flask/Jinja/SQLite, API tương thích OpenAI tại https://openai.clawcode.one/v1, alias combo. Chưa biết mô hình nền sau alias; không tự huấn luyện hay có pipeline embedding riêng.',
'Bản đồng bộ phản ánh trạng thái nguyên mẫu, không phải biên bản hoàn thành đề cương gốc. Thay đổi stack React/FastAPI/PostgreSQL và hướng Sentence Transformers cần GVHD xem xét. Các cam kết chưa có được giữ trong ma trận T01–T22, không bị xóa để tuyên bố hoàn thành.',
'AI trả trạng thái và trích dẫn cho từng yêu cầu; backend kiểm tra và tổng hợp trọng số. Luồng legacy vẫn nhận điểm ba nhóm từ AI khi chưa cấu hình yêu cầu riêng. TF-IDF/cosine [4] là chỉ số khác. Quản lý rủi ro theo định hướng [3] không phải chứng nhận công bằng hay ẩn danh.']),
('2. MỤC TIÊU ĐỀ TÀI',[
'Mục tiêu gốc: nguyên mẫu tuyển dụng xuyên suốt và kiểm chứng chất lượng trích xuất, đối sánh, xếp hạng trên dữ liệu có nhãn. Đã có nghiệp vụ ba vai trò; chưa có kết quả nghiên cứu chứng minh hiệu quả.',
'Ứng viên tải PDF text/DOCX, xem văn bản, nhập hoặc trích xuất 5 nhóm chuyên môn, sửa/xác nhận, nộp và theo dõi đơn. Nhà tuyển dụng quản lý JD, cấu hình yêu cầu, xem bảng bằng chứng, queue theo điểm và quyết định thủ công. Admin quản lý tài khoản, tin, tên kỹ năng và nhật ký.',
'Bộ nhập yêu cầu theo hàng gồm nội dung chính xác, bắt buộc/ưu tiên, trọng số 0–100 và áp dụng. Có thêm/xóa; tối đa 50; cần ít nhất một mục áp dụng có trọng số dương. Không có tự tách JD. JSON dự phòng giữ hoạt động khi JavaScript tắt hoặc dữ liệu lỗi; server vẫn xác thực hợp đồng.',
'Chưa có trích xuất liên hệ, chuẩn hóa alias kỹ năng, hợp khoảng thời gian chống cộng trùng, thành phần embedding riêng, bộ nhãn/split/độ đồng thuận và báo cáo accuracy. Chức năng ranking đã có không thay thế đánh giá chất lượng ranking.',
'Nghiệm thu phải tách kiểm thử phần mềm khỏi thực nghiệm khoa học. Demo và test pass không là tỷ lệ chính xác AI.']),
('3. ĐỐI TƯỢNG, PHẠM VI NGHIÊN CỨU',[
'Giữ phạm vi nghiên cứu dự kiến: CNTT thực tập/nhân viên mới, CV tiếng Việt xen thuật ngữ Anh. Đây không phải giới hạn nghề được code cưỡng chế. Mục tiêu dữ liệu gốc 100–150 CV, 15–20 JD, khoảng 300 cặp vẫn chưa thực hiện.',
'PDF có text và DOCX; không OCR. Giới hạn 10 MB/40.000 ký tự; PDF tối đa 100 trang; kiểm soát ZIP DOCX. Không bảo đảm giữ thứ tự bố cục phức tạp. Không xác thực bằng cấp hay kinh nghiệm.',
'Flask Blueprints, Jinja, CSS/JavaScript, SQLAlchemy, SQLite mặc định, Alembic/Flask-Migrate, Waitress loopback. Không có React/FastAPI/embedding cục bộ trong luồng chạy.',
'Consent riêng cho extraction và assessment. AI thực tế gửi dữ liệu chuyên môn đã redaction tới provider ngoài; thủ công không cần API. Redaction không bảo đảm ẩn danh; không gửi khóa tới frontend hay tài liệu.',
'Snapshot CV/consent khi nộp, JD/tiêu chí khi phân tích; bản cũ không đổi khi chỉnh hồ sơ/JD. Bỏ consent sau không thu hồi đơn cũ. Nhà tuyển dụng sở hữu JD được tải tệp gốc nếu ownership đúng, có audit; CV gắn đơn không xóa được. Chưa có vòng đời xóa toàn tài khoản/thu hồi lịch sử.']),
('4. NỘI DUNG NGHIÊN CỨU',[
'Khóa luận giữ sáu chương dự kiến: (1) tổng quan; (2) cơ sở lý thuyết/công nghệ; (3) phân tích thiết kế; (4) xây dựng hệ thống; (5) thực nghiệm và đánh giá; (6) kết luận/giới hạn. Không viết kế hoạch như kết quả đã đo.',
'Requirements-v2: mỗi ID có met, not_met hoặc unknown; bắt buộc trích CV khi met/not_met và trích nội dung yêu cầu JD. Thiếu dữ liệu phải unknown. Validator kiểm tra chuỗi có trong nguồn, không kiểm chứng entailment, sự thật hay thiên lệch.',
'Với tập áp dụng A: D=Σwᵢ; L=100×Σ(wᵢ cho met)/D; U=L+100×Σ(wᵢ cho unknown)/D. Mục applicable=false không vào D. total=L nếu không có trọng số unknown, ngược lại null; làm tròn 2 chữ số. known_weight là tỷ trọng có trạng thái biết, không là độ tin cậy. mandatory không tự động loại.',
'Legacy requirements=[]: ba nhóm skills/experience/education, trọng số tổng 100 (mặc định 50/30/20), điểm AI 0–100 hoặc null. Backend tính L=Σaᵢwᵢ/100 cho nhóm biết; U=L+trọng số nhóm null. Không tái chuẩn hóa trọng số legacy. Dự án gộp experience, chứng chỉ gộp education. Chưa có thành phần ngữ nghĩa riêng.',
'Queue recruiter nhóm theo JD, total đầy đủ giảm dần, hòa điểm mã đơn tăng dần. Chọn completed mới nhất khớp JD/CV; failed sau không xóa valid, unknown mới thay known cũ. Unknown/stale/chưa phân tích không xếp hạng; không so giữa JD.',
'Baseline UI fit TF-IDF unigram/bigram trên mỗi cặp profile snapshot/JD hiện tại; baseline nghiên cứu fit một lần trên development_corpus rồi transform test, tie candidate ID. Không đánh đồng hai baseline. scripts/evaluate.py yêu cầu input có extraction/ranking/development_corpus/baseline_groups.',
'Giao thức helper đã đúng nhãn nguyên 0–3, positive>=2, k=5, nhóm >=5; nDCG dùng gain 2^r−1, discount log2. Người nghiên cứu vẫn cần đủ pool, split theo người/JD, loại trùng, khóa test, hai người chấm độc lập một phần, báo cáo bất đồng và số mẫu.',
'Chưa có báo cáo extraction theo trường trên dữ liệu thật, so sánh phương pháp trên cùng pool, ablation, latency từng bước, fairness hay kiểm tra bất biến điểm đủ mạnh. Không thể ablate embedding chưa có.']),
('5. KẾT QUẢ DỰ KIẾN CỦA ĐỒ ÁN',[
'Đã có nguyên mẫu local, quyền sở hữu/CSRF, upload, xác nhận, snapshot, gọi AI, kiểm tra bằng chứng, tổng hợp điểm, queue và quyết định thủ công. Bộ test mới: 41 passed in 52.37s; compileall sạch; flask db check: No new upgrade operations detected. Không là benchmark hay accuracy.',
'Live requirements-v2 trên CV/JD tổng hợp: đơn #8, analysis #4, combo, complete. Python met, AWS certification unknown, SQL met nhưng không áp dụng. Backend lưu L=70, U=100, total=null, known_weight=70. Quote validation và tính lại từ snapshot khớp. Queue trước sửa JD là chưa đủ dữ liệu; sau sửa là lỗi thời.',
'Lần gọi đầu đơn #7 failed vì provider trích câu JD thay vì nội dung requirement. Probe thật xác nhận nguyên nhân; sửa prompt để chỉ rõ nguồn quote, không nới validator. Lần sau thành công không bảo đảm mọi lần sau hay độ chính xác.',
'Bằng chứng: docs/evidence/defense/verification.json và initial-failure.json, provider-probe.json; scripts/defense_verify.py. Browser 1440×1000/390×844, lưu form và tải lại đúng; tải gốc byte-identical cho chủ JD, candidate/recruiter khác 403, anonymous 302. Không gọi live extraction trong lượt này.',
'Còn phải bàn giao nghiên cứu theo cam kết: dữ liệu hợp pháp và nhãn, split, hướng dẫn nhãn, kết quả so sánh, lỗi, thời gian và giới hạn. Snapshot/consent/audit là hỗ trợ vận hành, không là đóng góp thuật toán mới.']),
('6. KẾ HOẠCH THỰC HIỆN',[
'Giữ 16 tuần dự kiến từ khi được duyệt, chưa quy đổi lịch thực tế. Tuần 1–2: duyệt thay đổi stack/phương pháp và khoảng trống; 3–4: dữ liệu, hướng dẫn nhãn, chống rò rỉ; 5–6: chuẩn hóa kỹ năng và thời gian chồng lấn hoặc chấp thuận giới hạn có lý do.',
'Tuần 7–8: kiểm chứng live extraction, hoàn thiện vòng đời riêng tư; 9–10: rà rubric, ranking và giao thức đã triển khai; 11–12: hiệu chỉnh chỉ trên phát triển và khóa cấu hình; 13–14: thực nghiệm extraction/ranking/baseline/ablation có thể thực hiện và latency; 15–16: báo cáo số đo thật, tài liệu, slide và demo.',
'Không đánh dấu nghiên cứu hoàn thành vì demo chạy. Ưu tiên bảo vệ: trình bày thay đổi công khai, mở nguồn và evidence thật, giữ các thiếu sót normalization/overlap/dataset/model nền chưa biết; không chế số.']),
('7. TÀI LIỆU THAM KHẢO',[])]
GUIDE=[
('A. KIẾN TRÚC VÀ THUẬT TOÁN',PROPOSAL[2][1][2:]+PROPOSAL[3][1][1:]),
('B. THAO TÁC GIAO DIỆN',[
'/jobs/new hoặc edit: thêm hàng yêu cầu, nhập nguyên văn và chọn bắt buộc/ưu tiên, trọng số, áp dụng. Trọng số được chuẩn hóa chỉ cho nhánh yêu cầu. Xóa hết sẽ dùng legacy ba nhóm. Dữ liệu lỗi được server trả về để sửa, không âm thầm bỏ.',
'/candidates/resumes: đọc text chưa phải extraction. Nhập 5 nhóm thủ công hoặc consent extraction; xem lại rồi xác nhận. Bằng chứng extraction cũ không chứng minh nội dung sửa tay. Consent phân tích nằm trong snapshot đơn.',
'/recruitment/applications: queue có nhóm JD, thứ tự total giảm dần; bộ lọc giữ job. Unknown không gán 0, stale không xếp. Một fixture không chứng minh chất lượng ranking; tests riêng kiểm tra thứ tự/tie/failed-history.',
'/applications/<id>: baseline từ vựng, điểm tổng có trọng số và tỷ trọng đủ dữ liệu là ba thứ khác nhau. Analysis toàn chiều rộng dưới profile/quyết định. Xem từng quote và snapshot trước quyết định; không coi quote hợp lệ là suy luận đúng.',
'Tải CV gốc qua route recruiter có kiểm tra chủ JD/ứng viên; tệp có thể chứa dữ liệu cá nhân. Ghi chú lưu trên trang cho ứng viên, không gửi email. Người tuyển dụng tự cập nhật trạng thái.',
'Đọc kết quả legacy và requirements-v2 theo đúng prompt_version. “80 điểm kỹ năng” legacy do provider đề xuất; “met” v2 được backend chuyển 1. Hai cách không phải cùng rubric đã hiệu chuẩn.']),
('D. BẰNG CHỨNG VÀ GIỚI HẠN',PROPOSAL[4][1]+[
'Không có accuracy/F1/nDCG/Precision@5 thực nghiệm thực; không có bằng chứng combo tốt hơn TF-IDF; không có SLA, fairness hay production security certification. Live extraction chưa được lượt E2E này phủ. Mô hình nền sau combo chưa biết.',
'Provider dùng temperature=0, response_format=json_object, timeout connect/read=(10,90), không tools/auto retry. Không bảo đảm output tái lập hay toàn request chính xác 100 giây. Key server-side, không mở .env khi trình chiếu.']),
('E. KỊCH BẢN DEMO',[
'Bản mới phục vụ http://127.0.0.1:5001; port5000 có thể còn bản cũ, cần parent restart nếu muốn dùng. Chỉ dùng dữ liệu MÔ PHỎNG. Không mở khóa, password hay .env trên màn hình.',
'Tạo JD với Python mandatory 70, AWS certification preferred 30, SQL không áp dụng 20. Nhập CV tổng hợp có Python SQL, để certification trống. Xác nhận consent, nộp đơn, mở recruiter và phân tích. Không hứa trước AI sẽ cho đúng trạng thái.',
'Đọc quote CV và yêu cầu, chỉ ra total chưa có nếu unknown. Giải thích khoảng không là xác suất; mở queue xem chưa xếp hạng. Sửa JD rồi tải lại để thấy stale; lịch sử giữ snapshot cũ. Muốn kết quả current phải phân tích lại.',
'Đổi trạng thái và ghi chú là quyết định con người. Tải CV chỉ khi có quyền. Khi API lỗi, hiển thị failed thật và không có điểm; có thể mở lịch sử nhưng phải nói là lần cũ. Không dùng hard-code/mocks làm live result.',
'Mở matrix C để trả lời phạm vi hoàn thành; chỉ ra normalization, overlap, nghiên cứu dữ liệu và embedding còn thiếu.']),
('F. CÂU HỎI BẢO VỆ',[
'AI nào? Alias combo qua provider tương thích OpenAI; chưa biết model nền, không tự huấn luyện.',
'Đóng góp? Tích hợp nguyên mẫu, adapter, validation nguồn, tổng hợp thiếu dữ liệu, snapshot, quyền và kiểm thử; chưa chứng minh thuật toán mới hay hiệu quả tuyển dụng.',
'Bắt buộc nghĩa là tự loại? Không. Đây là nhãn yêu cầu và trạng thái bằng chứng; quyết định do recruiter.',
'Có quote là đúng? Không. Validator chỉ kiểm tra substring; không chứng minh entailment, CV thật hay quyết định công bằng.',
'Ranking đã có chưa? Có thứ tự operational theo JD/score/tie và stale/unknown; chưa có chất lượng ranking trên tập nhãn. Metric đúng công thức không thay thế dataset.',
'TF-IDF fit ở đâu? UI fit mỗi cặp; research helper fit development corpus và transform test. Chưa có so sánh cùng pool với phương pháp đề xuất.',
'41 tests có phải accuracy 100%? Không; kiểm thử phần mềm dùng dữ liệu tổng hợp và mock boundary ở unit test, riêng evidence E2E ghi rõ gọi thật.',
'300 cặp ở đâu? Mục tiêu gốc chưa thực hiện. Phải thu có phép, gán nhãn và khóa test trước báo cáo.',
'Vì sao thay stack? Hiện thực Flask/Jinja/SQLite khác định hướng gốc; công khai và xin GVHD chấp thuận, không nói React/FastAPI đã có.',
'Chuẩn hóa kỹ năng/chống trùng thời gian? Skill chỉ lưu tên, chưa alias pipeline; prompt nhắc overlap không phải thuật toán hợp khoảng. Còn thiếu.',
'Đã hoàn thành toàn bộ? Chưa. Nguyên mẫu và nhiều kiểm soát đã chạy, nghiên cứu và một số xử lý chuyên môn chưa có.']),
('G. CHECKLIST BÀN GIAO',[
'Điền thông tin bìa; gửi GVHD ma trận T01–T22 và thay đổi phương pháp. Không đổi cam kết thành kết quả bằng sửa Word.',
'Kiểm tra server phiên bản mới, consent, fixture mô phỏng, API; không lộ key. Bản ghi lịch sử #8 đã stale sau kiểm thử có chủ ý; không gọi đó là đánh giá JD hiện tại.',
'Đọc đúng hai công thức legacy/v2 và hai baseline. Không gọi interval là confidence hay coverage là xác suất. Không nói đã dùng embedding, model nền xác định hoặc dữ liệu thật chưa có.',
'Để tái chạy: scripts/defense_verify.py tạo account/CV/JD tổng hợp mới và gọi provider thật, có chi phí; không log credentials. Bộ test không gọi provider thật. verify_documents.py kiểm tra package/render/text/cover; LibreOffice xuất PDF.',
'Nguồn: đề cương gốc, approved design, alignment-changes, source/tests và evidence mới. Audit UI cũ là lịch sử trước sửa, không phải kết luận hiện tại. Không sửa dữ liệu có sẵn để làm đẹp kết quả.'])]
