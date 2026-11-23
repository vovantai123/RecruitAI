from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
import json
from lxml import etree
from docx import Document
from docx.text.paragraph import Paragraph

BASE=Path('E:/RecruitAI/docs/deliverables')
ORIGINAL=Path('C:/Users/Admin/Downloads/BM02_De cuong CT.docx')
CURRENT=BASE/'De_cuong_RecruitAI_dong_bo.docx'
OUT=BASE/'De_cuong_RecruitAI_dung_mau.docx'
hashes={str(p):sha256(p.read_bytes()).hexdigest() for p in [ORIGINAL,CURRENT]}
d=Document(ORIGINAL); prot=[deepcopy(p._p) for p in d.paragraphs]
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def signature(e):
 if e is None:return None
 return (e.tag,tuple(sorted(e.attrib.items())),tuple(signature(x) for x in e))
def replace(p,text):
 runs=p.runs
 runs[0].text=text
 for r in runs[1:]:r.text=''
# Cover retains all paragraph/run properties, artwork and section breaks.
replace(d.paragraphs[11],'ĐỀ TÀI: Xây dựng hệ thống tuyển dụng thông minh ứng dụng AI trong phân tích CV và đánh giá mức độ phù hợp của ứng viên')
for i in [16,20]:
 p=d.paragraphs[i]
 for r in p.runs:
  r.text=r.text.replace('ThS. Nguyễn Văn A','........................').replace('2016','........')
for r in d.paragraphs[28].runs:r.text=r.text.replace('2020','........')
# Blank personal values already present in template remain blank.
anchor=d.paragraphs[29]._p
for p in list(d.paragraphs[29:102]):p._p.getparent().remove(p._p)
end=d.paragraphs[29]._p
mapping=[]
def add(idx,text=None):
 el=deepcopy(prot[idx]); end.addprevious(el)
 if text is not None:replace(Paragraph(el,d._body),text)
 mapping.append((el,idx))
def body(text):add(30,text)
def section(idx,texts):
 add(idx)
 for text in texts:body(text)
section(29,[
'Trong tuyển dụng, hồ sơ ứng viên (CV) và bản mô tả công việc (JD) chứa nhiều thông tin chuyên môn nhưng thường khác nhau về cách diễn đạt, cấu trúc và mức độ chi tiết. Khi số lượng hồ sơ tăng, việc đọc từng tài liệu và đối chiếu các yêu cầu có thể tốn thời gian, đồng thời khó bảo đảm tính nhất quán giữa các lần sàng lọc. Một công cụ hỗ trợ cần giúp người tuyển dụng thấy được căn cứ đánh giá, thay vì chỉ đưa ra một điểm số tổng hợp không có giải thích.',
'Sự phát triển của xử lý ngôn ngữ tự nhiên tạo điều kiện nghiên cứu bài toán phân tích văn bản và đối sánh thông tin. Sentence-BERT [1] đề xuất biểu diễn câu phục vụ các bài toán tương đồng ngữ nghĩa; PhoBERT [2] cung cấp nền tảng mô hình ngôn ngữ cho tiếng Việt. Đây là các công trình liên quan để tham khảo phương pháp và đặc điểm ngôn ngữ, không phải mô hình đã được triển khai trong RecruitAI. Đối với văn bản tuyển dụng tiếng Việt xen thuật ngữ tiếng Anh, vẫn cần khảo sát dữ liệu và kiểm chứng trên các cặp CV–JD cụ thể trước khi kết luận về hiệu quả.',
'Bên cạnh phương pháp AI, biểu diễn TF-IDF kết hợp độ tương đồng cosine [4] có thể được dùng làm đường cơ sở. Phương pháp này phản ánh mức độ tương đồng từ vựng và có giới hạn khi cùng một kỹ năng được diễn đạt bằng các tên gọi khác nhau. Việc so sánh với đường cơ sở cần sử dụng cùng tập ứng viên và cùng quy tắc đánh giá, tránh nhầm lẫn giữa chỉ số minh họa trên giao diện và kết quả thực nghiệm nghiên cứu.',
'Đề tài định hướng xây dựng RecruitAI, một ứng dụng web hỗ trợ tiếp nhận CV, xác nhận thông tin chuyên môn, đối chiếu từng yêu cầu của JD và tổ chức danh sách ứng viên trong từng vị trí tuyển dụng. AI trả về trạng thái đáp ứng cùng trích dẫn; chương trình kiểm tra trích dẫn và tổng hợp điểm theo trọng số do nhà tuyển dụng cấu hình. Trường hợp chưa đủ thông tin được thể hiện riêng, không mặc nhiên xem là đạt hoặc không đạt.',
'Nguyên mẫu hiện sử dụng Flask, giao diện Jinja và cơ sở dữ liệu SQLite; chức năng AI gọi API tương thích OpenAI với bí danh combo. Chưa xác định mô hình nền đứng sau bí danh này và chưa có thành phần embedding cục bộ hay mô hình tự huấn luyện. Đề tài tập trung vào quy trình đối sánh có căn cứ, khả năng kiểm soát dữ liệu và thiết kế thực nghiệm; không đặt mục tiêu thay thế phỏng vấn, xác minh hồ sơ hoặc quyết định tuyển dụng của con người.',
'Việc sử dụng AI trong tuyển dụng đặt ra yêu cầu về quyền riêng tư, sai lệch và khả năng giải thích. Khung quản lý rủi ro AI của NIST [3] được tham khảo để nhận diện các vấn đề này. Đồng ý xử lý dữ liệu, giảm thông tin nhận dạng và lưu dấu vết thao tác là biện pháp hỗ trợ vận hành, không đồng nghĩa với bảo đảm ẩn danh hay chứng nhận hệ thống công bằng. Hiện chưa có bộ dữ liệu có nhãn và kết quả nghiên cứu đủ để tuyên bố độ chính xác hoặc lợi ích định lượng của RecruitAI.'
])
section(36,[
'Mục tiêu tổng quát là xây dựng và đánh giá một nguyên mẫu ứng dụng web hỗ trợ tuyển dụng, trong đó thông tin chuyên môn từ CV được tổ chức có cấu trúc và mức độ phù hợp với JD được trình bày kèm căn cứ. Hệ thống phục vụ bước sàng lọc ban đầu, cho phép người dùng xem xét, sửa thông tin và quyết định thủ công. Kết quả đề tài phải gồm sản phẩm phần mềm và báo cáo đánh giá trên dữ liệu hợp pháp; việc ứng dụng chạy được không thay thế bằng chứng về chất lượng phân tích.',
'Về nghiệp vụ ứng viên, đề tài hướng tới quy trình tải hồ sơ PDF có lớp văn bản hoặc DOCX, xem văn bản đã đọc, nhập hoặc yêu cầu AI trích xuất các nhóm thông tin chuyên môn, sửa và xác nhận trước khi nộp đơn. Ứng viên có thể theo dõi tình trạng đơn. Thông tin xác nhận giúp phân biệt nội dung do người dùng cung cấp với kết quả gợi ý của AI, đồng thời hạn chế việc dùng trực tiếp một bản trích xuất chưa được kiểm tra.',
'Về nghiệp vụ nhà tuyển dụng, mục tiêu là quản lý JD, cấu hình từng yêu cầu và trọng số, xem trạng thái đáp ứng cùng trích dẫn CV–JD, tổ chức hàng đợi trong từng vị trí và ghi nhận quyết định. Quản trị viên quản lý tài khoản, tin tuyển dụng, tên kỹ năng và nhật ký. Phân quyền phải bảo đảm người dùng chỉ được truy cập hồ sơ và tài nguyên thuộc phạm vi cho phép.',
'Về phương pháp, đề tài nghiên cứu cách biểu diễn yêu cầu với ba trạng thái đạt, không đạt và chưa rõ; kiểm tra nguồn trích dẫn; tổng hợp điểm có khoảng giới hạn khi thiếu thông tin. Mục tiêu là tránh tạo cảm giác chắc chắn giả từ một điểm số duy nhất. Tính hợp lệ của trích dẫn chỉ xác nhận chuỗi có trong nguồn, chưa chứng minh suy luận của AI đúng hoặc thông tin hồ sơ là sự thật.',
'Về thực nghiệm, dự kiến xây dựng dữ liệu có nhãn cho trích xuất và xếp hạng, quy tắc chấm thống nhất, cách chia tập tránh rò rỉ và đường cơ sở TF-IDF/cosine. Chất lượng trích xuất sẽ được đánh giá theo trường; chất lượng danh sách được đánh giá bằng các chỉ số xếp hạng phù hợp. Cần báo cáo số lượng mẫu, lỗi thường gặp và thời gian xử lý, không lấy kết quả kiểm thử phần mềm làm tỷ lệ chính xác AI.',
'Các công việc chưa hoàn thành gồm dữ liệu nghiên cứu có nhãn, đánh giá độ đồng thuận, chuẩn hóa tên gọi tương đương của kỹ năng, xử lý khoảng thời gian kinh nghiệm chồng lấn và báo cáo so sánh trên dữ liệu thật. Nội dung trích xuất liên hệ và vòng đời xóa dữ liệu cần được xem xét riêng. Những thay đổi về công nghệ và phương pháp so với định hướng ban đầu phải được người hướng dẫn xem xét; không tự loại bỏ cam kết chỉ vì nguyên mẫu hiện tại chưa đáp ứng.'
])
section(46,[
'Đối tượng nghiên cứu là văn bản CV, JD, thông tin chuyên môn đã được ứng viên xác nhận và các yêu cầu tuyển dụng do nhà tuyển dụng cấu hình. Đơn vị đối sánh là một hồ sơ ứng viên với một vị trí cụ thể. Các yếu tố được xem xét gồm kỹ năng, kinh nghiệm, học vấn, dự án và chứng chỉ; chúng là thông tin hỗ trợ, không phải bằng chứng đã xác minh về năng lực thực tế.',
'Phạm vi dữ liệu dự kiến tập trung vào tuyển dụng công nghệ thông tin ở mức thực tập và nhân viên mới, với CV tiếng Việt có thể xen thuật ngữ tiếng Anh. Đây là phạm vi nghiên cứu dự kiến, không phải giới hạn ngành nghề đã được phần mềm cưỡng chế. Kế hoạch thu thập khoảng 100–150 CV, 15–20 JD và khoảng 300 cặp CV–JD chưa được thực hiện; chỉ sử dụng dữ liệu có quyền sử dụng và sự đồng ý phù hợp.',
'Hồ sơ được tiếp nhận ở định dạng PDF có văn bản hoặc DOCX. Nguyên mẫu không có OCR cho tài liệu quét. Giới hạn tiếp nhận hiện tại là 10 MB, tối đa 40.000 ký tự và 100 trang đối với PDF, cùng kiểm soát cấu trúc ZIP của DOCX. Thứ tự văn bản trong bố cục nhiều cột hoặc phức tạp có thể không được giữ đầy đủ, vì vậy người dùng cần xem lại văn bản trước khi xác nhận.',
'Về công nghệ, ứng dụng được tổ chức bằng Flask, Jinja, CSS/JavaScript, SQLAlchemy và SQLite mặc định; có quản lý thay đổi cơ sở dữ liệu và chạy nguyên mẫu cục bộ. AI được truy cập qua API tương thích OpenAI với bí danh combo. Không mô tả RecruitAI là hệ thống dùng React/FastAPI hoặc có pipeline Sentence Transformers nếu các thành phần đó không hiện diện trong luồng chạy thực tế.',
'Ứng viên có thể nhập thông tin thủ công mà không gọi API. Khi dùng AI, sự đồng ý cho trích xuất và đánh giá được ghi nhận riêng; dữ liệu chuyên môn đã giảm thông tin nhận dạng được gửi tới nhà cung cấp ngoài. Biện pháp giảm thông tin nhận dạng không bảo đảm ẩn danh tuyệt đối. Khóa truy cập không được đưa vào giao diện hoặc tài liệu. Việc lựa chọn dữ liệu nghiên cứu phải cân nhắc rủi ro tiết lộ và thời hạn lưu trữ.',
'Nguyên mẫu lưu bản chụp thông tin CV và sự đồng ý tại thời điểm nộp đơn, cùng JD và tiêu chí tại thời điểm phân tích. Sửa hồ sơ hoặc JD không làm thay đổi nội dung bản chụp cũ. Rút sự đồng ý về sau chưa thu hồi lịch sử đơn đã nộp. Nhà tuyển dụng sở hữu JD được tải tệp gốc khi thỏa điều kiện phân quyền và thao tác được ghi nhật ký; CV đã gắn với đơn không được xóa trực tiếp. Vòng đời xóa toàn tài khoản và thu hồi lịch sử vẫn là giới hạn cần giải quyết.',
'Yêu cầu tuyển dụng được nhập theo từng hàng, gồm nội dung, tính bắt buộc hoặc ưu tiên, trọng số và lựa chọn áp dụng. Hệ thống cho phép thêm hoặc xóa, tối đa 50 yêu cầu; phải có ít nhất một yêu cầu áp dụng mang trọng số dương. Chưa có tự động tách JD thành yêu cầu. Dữ liệu gửi lên được kiểm tra ở phía máy chủ; cách nhập JSON dự phòng phục vụ trường hợp giao diện JavaScript không hoạt động.',
'Với mỗi yêu cầu, AI trả một trong ba trạng thái met, not_met hoặc unknown. Trạng thái met/not_met phải có trích dẫn CV và nội dung yêu cầu JD; khi thiếu dữ liệu phải ghi unknown. Backend kiểm tra trích dẫn có trong nguồn và tính điểm từ tập yêu cầu áp dụng. Cận dưới là tỷ lệ trọng số đã đạt; cận trên cộng thêm tỷ lệ trọng số chưa rõ. Khi còn trọng số chưa rõ, điểm tổng được để trống; yêu cầu không áp dụng bị loại khỏi mẫu số. Tính bắt buộc chưa tự động loại ứng viên.',
'Luồng tương thích khi chưa cấu hình yêu cầu riêng sử dụng ba nhóm kỹ năng, kinh nghiệm và học vấn; dự án thuộc kinh nghiệm, chứng chỉ thuộc học vấn. AI cung cấp điểm hoặc giá trị chưa biết cho từng nhóm, backend tổng hợp theo trọng số. Đây là cơ chế khác với đối sánh theo từng yêu cầu; cần phân biệt khi mô tả phương pháp và thiết kế thí nghiệm, không coi nó là một thành phần ngữ nghĩa độc lập.',
'Danh sách ứng viên được tổ chức trong cùng JD, ưu tiên điểm đầy đủ giảm dần và dùng mã đơn để xử lý hòa điểm. Kết quả chưa đủ dữ liệu, lỗi thời hoặc chưa phân tích không được xếp hạng như điểm hoàn chỉnh; không so trực tiếp điểm giữa các JD khác nhau. Quyết định tuyển dụng vẫn do nhà tuyển dụng đưa ra. Phần mềm không xác minh bằng cấp, không tự động bảo đảm công bằng và không đưa ra khuyến nghị có giá trị pháp lý.',
'Trong nghiên cứu, dữ liệu cần được chia theo ứng viên và JD, loại trùng, hiệu chỉnh trên tập phát triển và khóa tập kiểm tra. Dự kiến có hai người chấm độc lập một phần dữ liệu và báo cáo bất đồng. Đường cơ sở nghiên cứu được học từ tập phát triển rồi biến đổi tập kiểm tra; chỉ số tương đồng hiển thị trên từng cặp ở giao diện không được thay thế quy trình này. Báo cáo ablation chỉ áp dụng cho thành phần thực sự có trong hệ thống; không đánh giá loại bỏ embedding chưa được triển khai.'
])
add(55)
chapters=[('Chương 1: Giới thiệu tổng quan',['1.1. Bối cảnh và bài toán hỗ trợ tuyển dụng','1.2. Tình hình nghiên cứu liên quan','1.3. Mục tiêu, đối tượng và phạm vi nghiên cứu']),('Chương 2: Cơ sở lý thuyết và công nghệ',['2.1. Xử lý văn bản CV–JD và thông tin chuyên môn','2.2. AI qua API, trích dẫn và giới hạn suy luận','2.3. TF-IDF, cosine và các chỉ số đánh giá','2.4. Flask, Jinja và cơ sở dữ liệu SQLite']),('Chương 3: Phân tích và thiết kế hệ thống',['3.1. Yêu cầu nghiệp vụ và ba vai trò người dùng','3.2. Thiết kế dữ liệu, bản chụp và phân quyền','3.3. Quy trình tiếp nhận, xác nhận và nộp hồ sơ','3.4. Yêu cầu tuyển dụng, đồng ý xử lý và nhật ký']),('Chương 4: Xây dựng hệ thống RecruitAI',['4.1. Đọc tài liệu và trích xuất thông tin chuyên môn','4.2. Đối sánh theo yêu cầu và kiểm tra trích dẫn','4.3. Tổng hợp trọng số, khoảng điểm và dữ liệu chưa rõ','4.4. Hàng đợi ứng viên và quyết định thủ công']),('Chương 5: Thực nghiệm và đánh giá',['5.1. Dữ liệu, hướng dẫn nhãn và chia tập','5.2. Đánh giá trích xuất theo trường thông tin','5.3. So sánh xếp hạng với đường cơ sở','5.4. Phân tích lỗi, thời gian và rủi ro']),('Chương 6: Kết luận và hướng phát triển',['6.1. Kết quả đạt được theo bằng chứng thực nghiệm','6.2. Giới hạn và các cam kết chưa hoàn thành','6.3. Hướng phát triển'])]
for title,items in chapters:
 add(59,title)
 for t in items:add(60,t)
body('Phần thực nghiệm dự kiến sử dụng nhãn mức độ phù hợp 0–3, coi mức từ 2 là phù hợp và đánh giá danh sách ở k = 5 trên nhóm có đủ ứng viên. Các chỉ số dự kiến gồm Precision@5 và nDCG@5; kết quả trích xuất phải được báo cáo riêng theo trường. Cần thống nhất hướng dẫn nhãn, kích thước tập và cách xử lý thiếu dữ liệu trước khi tiến hành. Hiện chưa có số đo thực nghiệm trên dữ liệu thật để điền vào các chương kết quả.')
section(80,[
'Kết quả dự kiến là nguyên mẫu RecruitAI phục vụ ba vai trò, hỗ trợ tiếp nhận và xác nhận hồ sơ, quản lý JD và yêu cầu, đối sánh có trích dẫn, trình bày khoảng điểm khi chưa đủ thông tin, tổ chức danh sách trong từng vị trí và ghi nhận quyết định thủ công. Các chức năng hỗ trợ về phân quyền, bản chụp dữ liệu, đồng ý xử lý và nhật ký được mô tả cùng giới hạn vận hành, không xem là đóng góp thuật toán mới.',
'Sản phẩm bàn giao dự kiến gồm mã nguồn, hướng dẫn cài đặt và sử dụng, thiết kế dữ liệu, tài liệu kiểm thử và khóa luận. Phần nghiên cứu cần có dữ liệu được phép sử dụng, hướng dẫn chấm nhãn, quy tắc chia tập, cấu hình phương pháp, kết quả so sánh với đường cơ sở và phân tích lỗi. Báo cáo phải ghi rõ số mẫu, cách đo thời gian và các giới hạn để người đọc có thể kiểm tra hoặc tái lập.',
'Nguyên mẫu đã có các chức năng nghiệp vụ và cơ chế đối sánh hỗ trợ, nhưng dữ liệu có nhãn, kiểm chứng chất lượng trích xuất và xếp hạng, xử lý tên kỹ năng tương đương và thời gian kinh nghiệm chồng lấn vẫn chưa hoàn thành. Không đặt trước tỷ lệ chính xác hoặc tuyên bố phương pháp tốt hơn đường cơ sở khi chưa có thực nghiệm. Kết quả kỳ vọng là đánh giá trung thực khả năng và giới hạn của hệ thống trong phạm vi đã được duyệt.'
])
add(85)
body('Kế hoạch dự kiến kéo dài 16 tuần kể từ khi đề cương được duyệt; mốc lịch cụ thể sẽ thống nhất với giáo viên hướng dẫn. Các hoạt động dưới đây là công việc dự kiến, không phải xác nhận đã hoàn thành.')
for label,task in [('Tuần 1–2','Rà soát yêu cầu; duyệt công nghệ, phương pháp và phạm vi.'),('Tuần 3–4','Thu thập dữ liệu hợp pháp; xây dựng nhãn và quy tắc chia tập.'),('Tuần 5–6','Chuẩn hóa kỹ năng; xử lý kinh nghiệm chồng lấn hoặc ghi giới hạn.'),('Tuần 7–8','Kiểm chứng trích xuất; hoàn thiện kiểm soát dữ liệu và quyền riêng tư.'),('Tuần 9–10','Rà đối sánh, trích dẫn, khoảng điểm và giao thức xếp hạng.'),('Tuần 11–12','Hiệu chỉnh trên tập phát triển; khóa cấu hình thực nghiệm.'),('Tuần 13–14','Đánh giá trích xuất, xếp hạng, đường cơ sở và thời gian.'),('Tuần 15–16','Viết khóa luận; hoàn thiện tài liệu, slide và chuẩn bị bảo vệ.')]:add(86,label+'\t\t'+task)
add(92)
refs=[('[1] Reimers, N. và Gurevych, I. (2019), ','Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks',', EMNLP-IJCNLP, tr. 3982–3992. DOI: 10.18653/v1/D19-1410. https://aclanthology.org/D19-1410/.'),('[2] Nguyen, D. Q. và Nguyen, A. T. (2020), ','PhoBERT: Pre-trained language models for Vietnamese',', Findings of EMNLP 2020, tr. 1037–1042. DOI: 10.18653/v1/2020.findings-emnlp.92. https://aclanthology.org/2020.findings-emnlp.92/.'),('[3] NIST (2023), ','Artificial Intelligence Risk Management Framework (AI RMF 1.0)',', NIST AI 100-1. https://doi.org/10.6028/NIST.AI.100-1.'),('[4] scikit-learn, ','TfidfVectorizer; cosine_similarity',', tài liệu API: sklearn.feature_extraction.text.TfidfVectorizer và sklearn.metrics.pairwise.cosine_similarity. https://scikit-learn.org/stable/.')]
for parts in refs:
 el=deepcopy(prot[98]);end.addprevious(el)
 p=Paragraph(el,d._body)
 for r,t in zip(p.runs,parts):r.text=t
 mapping.append((el,98))
# Remove only empty cover spacer rows; keep retained formatting and section geometry.
removed_cover_spacer_indices=[27,26,25]
for i in removed_cover_spacer_indices:
 p=d.paragraphs[i]
 assert not p.text.strip() and not p._p.xpath('.//w:drawing | .//w:pict | .//w:br | ./w:pPr/w:sectPr')
 p._p.getparent().remove(p._p)
d.save(OUT)
# Restore byte-identical package parts outside the edited document XML.
with ZipFile(OUT) as z:newdoc=z.read('word/document.xml')
with ZipFile(ORIGINAL) as z:
 parts={n:z.read(n) for n in z.namelist()}
with ZipFile(OUT,'w',ZIP_DEFLATED) as z:
 for n,b in parts.items():z.writestr(n,newdoc if n=='word/document.xml' else b)
with ZipFile(OUT) as z:
 unchanged={n:z.read(n)==b for n,b in parts.items() if n!='word/document.xml'}
checks=[]
for el,idx in mapping:
 p=Paragraph(el,d._body);pr=Paragraph(prot[idx],d._body)
 checks.append({'text':p.text,'prototype':idx,'paragraph_properties_identical':signature(el.find(W+'pPr'))==signature(prot[idx].find(W+'pPr')),'run_properties_match_prototype':all(signature(r._r.rPr) in [signature(x._r.rPr) for x in pr.runs] for r in p.runs)})
sections_original=[signature(x) for x in etree.fromstring(parts['word/document.xml']).iter(W+'sectPr')]
sections_output=[signature(x) for x in etree.fromstring(newdoc).iter(W+'sectPr')]
report={'output':str(OUT),'original_hashes':hashes,'originals_unchanged':all(sha256(Path(p).read_bytes()).hexdigest()==h for p,h in hashes.items()),'unchanged_package_parts':unchanged,'sections_identical':sections_original==sections_output,'paragraph_comparisons':checks,'all_prototype_properties_match':all(x['paragraph_properties_identical'] and x['run_properties_match_prototype'] for x in checks),'body_prototype':30,'body_color_reason':'Black uncolored paragraph 30 selected for substantive prose; blue instructional/example paragraphs removed. Original blue chapter/schedule/bibliography prototype formatting retained as requested.','signature_paragraphs_unchanged':all(signature(d.paragraphs[-(110-i)]._p)==signature(prot[i]) for i in [106,107]) if False else all(signature(x)==signature(y) for x,y in zip(list(d._element.body)[-8:-1],list(Document(ORIGINAL)._element.body)[-8:-1])),'exceptions':['reduced blank spacer rows to accommodate longer title; fonts/colors/margins unchanged. Removed original empty cover paragraphs 25–27 only (one and two removed rows were tested and still produced a two-page cover); original 20 pt bold title and section geometry retained.','Body uses existing black prototype rather than blue sample prose; chapter, schedule and bibliography use corresponding original prototypes.','No claim of pixel-identical pagination or identical rendering across Word and LibreOffice.']}
(BASE/'formatting_comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in report.items() if k not in ['paragraph_comparisons','unchanged_package_parts']},ensure_ascii=False,indent=2))
assert report['originals_unchanged'] and report['sections_identical'] and report['all_prototype_properties_match'] and all(unchanged.values())
