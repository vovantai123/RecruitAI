from pathlib import Path
from copy import deepcopy
from zipfile import ZipFile
import json
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT=Path(__file__).parent
ORIGINAL=Path('C:/Users/Admin/Downloads/De_cuong_Tuyen_dung_thong_minh_AI.docx')
TITLE='Xây dựng hệ thống tuyển dụng thông minh ứng dụng AI trong phân tích CV và đánh giá mức độ phù hợp của ứng viên'

def setup(d):
    fresh=Document()
    for name in ['Heading 1','Heading 2','Heading 3','Table Grid']:
        if name not in d.styles:
            d.styles.element.append(deepcopy(fresh.styles[name].element))
    s=d.styles['Normal']; s.font.name='Times New Roman'; s.font.size=Pt(12)
    s.paragraph_format.space_after=Pt(7); s.paragraph_format.line_spacing=1.15; s.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
    for name,size in [('Heading 1',15),('Heading 2',13),('Heading 3',12)]:
        s=d.styles[name]; s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.color.rgb=RGBColor.from_string('17365D'); s.paragraph_format.keep_with_next=True
    for section in d.sections:
        section.page_width=Cm(21); section.page_height=Cm(29.7)
        section.top_margin=Cm(2); section.bottom_margin=Cm(2); section.left_margin=Cm(2.7); section.right_margin=Cm(2)
    d.core_properties.author=''; d.core_properties.last_modified_by=''; d.core_properties.subject='Đối chiếu mã nguồn thực tế; không công bố kết quả nghiên cứu chưa đo'

def p(d,t): d.add_paragraph(t)
def h(d,t,level=2): d.add_heading(t,level)
def page(d,t): d.add_page_break(); h(d,t,1)
def bullets(d,items):
    for t in items: p(d,'• '+t)
def table(d,headers,rows,widths=None):
    t=d.add_table(rows=1, cols=len(headers)); t.style='Table Grid'
    for c,v in zip(t.rows[0].cells,headers): c.text=v
    pr=t.rows[0]._tr.get_or_add_trPr(); repeat=OxmlElement('w:tblHeader'); pr.append(repeat)
    for row in rows:
        cells=t.add_row().cells
        for c,v in zip(cells,row): c.text=str(v)
    for row in t.rows:
        pr=row._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
        for i,c in enumerate(row.cells):
            if widths: c.width=Cm(widths[i])
            for para in c.paragraphs:
                para.paragraph_format.space_after=Pt(4); para.paragraph_format.line_spacing=1.05
                for r in para.runs: r.font.size=Pt(10)
    return t

def footer(d):
    sec=d.sections[-1]; sec.different_first_page_header_footer=False; sec.footer.is_linked_to_previous=False
    para=sec.footer.paragraphs[0]; para.text='RecruitAI • Tài liệu đối chiếu | '; para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    f=OxmlElement('w:fldSimple'); f.set(qn('w:instr'),'PAGE'); para._p.append(f)

from current_content import UPDATES, PROPOSAL, GUIDE

matrix=[('T01 • §3.3', 'React / FastAPI / PostgreSQL', 'THAY ĐỔI: Flask + Jinja, SQLite mặc định; Waitress local. Không có React/FastAPI trong luồng thực tế. Cần giảng viên duyệt thay đổi.', 'recruitai/__init__.py; templates/; run.py'), ('T02 • §3.3, §4', 'Sentence Transformers, embedding đa ngôn ngữ, đối sánh ngữ nghĩa riêng', 'CHƯA CÓ pipeline embedding cục bộ. AI là chat/completions qua provider; combo chỉ là alias, chưa biết mô hình nền. Không có thí nghiệm chọn mô hình tiếng Việt.', 'services/ai.py:5–7,24–29,51–59'), ('T03 • §2, §5', 'Ba vai trò; đăng tin → nộp → phân tích → quyết định', 'ĐÃ CÓ luồng ứng viên/nhà tuyển dụng/admin. Xác nhận hồ sơ thủ công, gửi đơn và quyết định hoạt động; AI có consent. Đây là hoàn thành nghiệp vụ, không phải độ chính xác.', 'auth.py; jobs.py; candidates.py; recruitment.py; tests/test_workflows.py'), ('T04 • §2, §3.3', 'Trích xuất liên hệ, học vấn, kỹ năng, kinh nghiệm, dự án, chứng chỉ', 'MỘT PHẦN: 5 nhóm chuyên môn; không có trường trích xuất liên hệ. Liên hệ tài khoản không tương đương liên hệ CV. Có API trích xuất và sửa thủ công; smoke live chỉ đánh giá, không kiểm chứng live extraction.', 'services/ai.py:FIELDS; candidates.py:54–69; scripts/smoke.py:46–61'), ('T05 • §3.3, §4', 'Danh mục kỹ năng, từ đồng nghĩa, chuẩn hóa để đối sánh', 'MỘT PHẦN: admin thêm/xóa tên Skill, chưa nối vào extraction/scoring. Không có từ điển alias/ontology, bộ chuẩn hóa kỹ năng có kiểm chứng.', 'admin.py:30–41; models.py:78–80; services/ai.py'), ('T06 • §3.3', 'Loại chồng lấn thời gian làm việc', 'CHƯA CÓ thuật toán phân tích khoảng thời gian và hợp các khoảng. Regex chỉ bảo toàn một số chuỗi năm khi che số điện thoại; không tính số năm chống trùng.', 'services/ai.py:redact; services/scoring.py'), ('T07 • §2, §4', 'Bộ tiêu chí, điều kiện bắt buộc, ba trạng thái cho từng yêu cầu', 'ĐÃ CÓ bộ nhập theo hàng: nội dung, bắt buộc/ưu tiên, trọng số, áp dụng, thêm/xóa. AI trả met/not_met/unknown theo ID; không tự tách JD, không tự loại.', 'static/app.js; services/requirements.py; tests/test_requirement_editor.py'), ('T08 • §4', '4 thành phần gồm ngữ nghĩa riêng; tự chuẩn hóa tiêu chí không áp dụng', 'THAY ĐỔI: requirements-v2 tổng hợp trạng thái từng yêu cầu, loại mục không áp dụng và chuẩn hóa trọng số còn lại. Chưa có thành phần embedding/ngữ nghĩa riêng. requirements=[] giữ ba nhóm legacy.', 'services/requirements.py; services/scoring.py'), ('T09 • §4', 'Điểm thành phần, tổng, khoảng điểm khi thiếu', 'ĐÃ CÓ khoảng điểm: legacy nhận điểm nhóm; v2 ánh xạ met=1, not_met=0, unknown=[0,1]. Total=null khi còn trọng số chưa rõ. Trọng số chưa hiệu chỉnh; khoảng không phải khoảng tin cậy.', 'services/scoring.py; services/requirements.py'), ('T10 • §2, §4', 'Bằng chứng từ CV và JD; không tự bổ sung', 'ĐÃ CÓ kiểm tra trích dẫn CV/profile và nội dung yêu cầu JD cho requirements-v2; legacy chỉ CV. Chỉ xác minh chuỗi có trong nguồn, không xác minh ngữ nghĩa hay sự thật. Sửa tay chưa bị ràng buộc CV gốc.', 'services/requirements.py; services/ai.py'), ('T11 • §2, §5', 'Lưu phiên bản CV/JD/bộ tiêu chí', 'ĐÃ CÓ snapshot hồ sơ/consent khi nộp; JD + trọng số được chụp khi phân tích, không phải khi nộp đơn. Lịch sử model alias/prompt; cảnh báo JD cũ. Snapshot là bảo toàn tại tầng ứng dụng, không phải lưu trữ chống sửa ở cấp quản trị DB.', 'recruitment.py:24–25,67–72; models.py; analysis.html'), ('T12 • §2, §4', 'Xếp hạng ứng viên; nDCG@5 / Precision@5', 'ĐÃ CÓ xếp theo JD, điểm đầy đủ giảm dần, đồng điểm mã đơn tăng dần. Completed mới nhất khớp phiên bản JD/CV được dùng; failed sau không xóa kết quả tốt, unknown mới thay known cũ. Unknown/stale/absent không xếp hạng. Chưa đo chất lượng trên tập nhãn.', 'services/ranking.py; recruitment.py; tests/test_alignment.py'), ('T13 • §3.2', '100–150 CV, 15–20 JD, khoảng 300 cặp gán nhãn', 'CHƯA CÓ bộ dữ liệu thực được gán nhãn và đánh giá. Đây vẫn là quy mô mục tiêu, không phải dữ liệu đã thu. Fixture/smoke là tổng hợp.', 'docs/final-verification.md; docs/evidence/smoke.json'), ('T14 • §3.4, §4', 'Chia phát triển/kiểm thử theo người và JD, nhãn 0–3, hai người gán nhãn', 'CHƯA CÓ tập cố định, chống trùng/chống rò rỉ, đánh giá bất đồng, hướng dẫn nhãn thực thi hay độ đồng thuận. Không suy ra hoàn thành từ unit test.', 'scripts/evaluate.py; tests/test_evaluation.py'), ('T15 • §2, §4', 'TF–IDF + cosine làm đường cơ sở so sánh', 'ĐÃ CÓ baseline UI fit từng cặp và baseline nghiên cứu fit một lần development_corpus rồi transform test; hòa điểm candidate ID. Split và chống rò rỉ do người thực nghiệm bảo đảm. Chưa có kết quả so sánh.', 'services/baseline.py; scripts/evaluate.py'), ('T16 • §4', 'Precision@5 với nhãn ≥2; nhóm ít nhất 5; nhãn 0–3', 'ĐÃ SỬA: nhãn nguyên 0–3, positive>=2, k=5, nhóm >=5; nhóm ngắn bị từ chối. nDCG gain=2^r−1, log2 discount. Helper không chứng minh pool/nhãn/split hợp lệ.', 'services/baseline.py:ranking_metrics; tests/test_alignment.py'), ('T17 • §4', 'Đánh giá trích xuất từng trường; so sánh TF–IDF/ngữ nghĩa/kết hợp, ablation', 'MỘT PHẦN: extraction strip/casefold/set và macro; research baseline sinh ranking TF-IDF. Chưa báo cáo theo trường, chưa chạy phương pháp đề xuất cùng pool, chưa thực nghiệm/ablation, chưa có embedding.', 'services/baseline.py; scripts/evaluate.py'), ('T18 • §4', 'Đo thời gian từng bước, cấu hình, cache; kiểm tra đổi tên và công bằng', 'CHƯA CÓ nghiên cứu latency theo giai đoạn hay kiểm tra bất biến điểm/công bằng trên tập CV. Test che dữ liệu không thay thế kiểm tra công bằng. Thời gian pytest không là latency AI.', 'tests/test_ai.py; test_review_regressions.py; docs/final-verification.md'), ('T19 • §3.3, §3.4', 'Tải CV cho chủ và nhà tuyển dụng; hỗ trợ xóa hồ sơ; nhật ký truy cập', 'MỘT PHẦN: chủ CV tải gốc; recruiter sở hữu JD tải CV của đơn nếu ownership resume/candidate khớp; tải thành công có audit. Chưa log mọi lượt xem, chưa xóa tài khoản/thu hồi consent lịch sử; CV có đơn bị chặn xóa.', 'recruitment.py:download; candidates.py; tests/test_alignment.py'), ('T20 • §3.2', 'PDF text/DOCX; không OCR trong cốt lõi', 'ĐÃ CÓ đọc text, giới hạn 10 MB/40.000 ký tự; PDF tối đa 100 trang; DOCX giới hạn giải nén. Chưa bảo đảm giữ đúng thứ tự bố cục phức tạp. OCR đã nằm ngoài phạm vi gốc, không phải thiếu mới.', 'services/documents.py; tests/test_documents.py'), ('T21 • §3.3, §3.4', 'Không bắt buộc gửi CV ra ngoài; giảm dữ liệu nhạy cảm', 'MỘT PHẦN: nghiệp vụ thủ công không cần provider, nhưng nút AI thực tế phải gửi dữ liệu ra provider. Redaction giảm rủi ro, không bảo đảm ẩn danh. Consent là snapshot, không tự thu hồi các đơn cũ.', 'services/ai.py; candidates.py; recruitment.py:62–66'), ('T22 • §4, §5', 'Kiểm thử chức năng/phân quyền và khả năng vận hành', 'ĐÃ KIỂM TRA: 41 tests, compileall, migration drift sạch. Live requirements-v2 combo: quote validation, điểm lưu, unknown/stale, tải có quyền, desktop/mobile. Lần đầu lỗi JD quote; sửa prompt chứ không nới validator. Không là accuracy/production-ready.', 'docs/defense-verification.md; docs/evidence/defense/verification.json')]
refs=['[1] Reimers, N. và Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. EMNLP-IJCNLP, tr. 3982–3992. DOI: 10.18653/v1/D19-1410. https://aclanthology.org/D19-1410/ — cơ sở liên quan, chưa triển khai.', '[2] Nguyen, D. Q. và Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of EMNLP 2020, tr. 1037–1042. DOI: 10.18653/v1/2020.findings-emnlp.92. https://aclanthology.org/2020.findings-emnlp.92/ — nền tảng NLP tiếng Việt, không phải model đang dùng.', '[3] NIST (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1. https://doi.org/10.6028/NIST.AI.100-1 — định hướng quản lý rủi ro, không chứng nhận RecruitAI tuân thủ.', '[4] scikit-learn. TfidfVectorizer; cosine_similarity, tài liệu API. https://scikit-learn.org/stable/ — API: sklearn.feature_extraction.text.TfidfVectorizer; sklearn.metrics.pairwise.cosine_similarity — thư viện đường cơ sở thực tế.']
matrix=[(ident,promise,*UPDATES.get(ident[:3],(status,source))) for ident,promise,status,source in matrix]
d=Document(ORIGINAL)
cut=d.paragraphs[29]._p
started=False
for child in list(d._element.body):
    if child is cut: started=True
    if started and child.tag!=qn('w:sectPr'): d._element.body.remove(child)
setup(d); footer(d)
for index,(title,paragraphs) in enumerate(PROPOSAL):
    if index: page(d,title)
    else: h(d,title,1)
    for text in paragraphs:p(d,text)
for text in refs:p(d,text)
table(d,['XÁC NHẬN CỦA GIÁO VIÊN HƯỚNG DẪN','SINH VIÊN THỰC HIỆN'],[('(ký và ghi rõ họ tên)\n\n\n','(ký và ghi rõ họ tên)\n\n\n')])
d.save(OUT/'De_cuong_RecruitAI_dong_bo.docx')
g=Document();setup(g);footer(g)
h(g,'RECRUITAI — HƯỚNG DẪN TRÌNH BÀY',1)
p(g,TITLE)
p(g,'Bản đối chiếu hiện thực 28/09/2026. Nguyên mẫu có kiểm chứng, chưa hoàn thành nghiên cứu. Sinh viên/GVHD: ........................................')
for index,(title,paragraphs) in enumerate(GUIDE):
    page(g,title)
    for text in paragraphs:p(g,text)
    if index==1:
        page(g,'C. MA TRẬN CAM KẾT GỐC — KHÔNG XÓA NGHĨA VỤ')
        for ident,promise,status,source in matrix:
            h(g,ident+' — '+promise);p(g,status);g.paragraphs[-1].paragraph_format.keep_with_next=True;p(g,'Dấu vết: '+source)
for text in refs:p(g,text)
g.save(OUT/'Huong_dan_trinh_bay_RecruitAI.docx')
(OUT/'traceability.json').write_text(json.dumps([dict(id=a,promise=b,status=c,source=e) for a,b,c,e in matrix],ensure_ascii=False,indent=2),encoding='utf-8')
print('Created current proposal and guide; traceability entries:',len(matrix))
