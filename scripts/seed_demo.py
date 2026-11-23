"""Seed demo accounts, real job postings and matching synthetic CVs.

Job 1 is the verbatim ITviec posting "Junior AI Application Dev (Machine
Learning, Python, LLM)" by FPT Securities. Job 2 mirrors the ITviec listing
"[HN] Data Analyst (Up to 1000$)" by Giao Hang Tiet Kiem (title, company,
location and skill tags are real; the description is a condensed rewrite).
Candidates are synthetic profiles written to match those postings — no real
person's CV is stored.

Idempotent: re-running replaces all data owned by the demo accounts. Run:
    .venv\\Scripts\\python scripts\\seed_demo.py
"""
from pathlib import Path
from uuid import uuid4

from docx import Document

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from recruitai import create_app
from recruitai.extensions import db
from recruitai.models import User, Job, Resume, Application

PASSWORD = 'Demo!23456'

RECRUITER = {'name': 'Nhà tuyển dụng Demo', 'email': 'demo.ntd@recruitai.vn'}

FPT_JD = (
    'Mô tả công việc\n'
    '- Tham gia phát triển các sản phẩm/solution AI (như chatbot, hệ thống tổng hợp tài liệu, trợ lý phân tích dữ liệu) cho doanh nghiệp và khách hàng\n'
    '- Thiết kế và xây dựng các Agent tự động hoá quy trình, hệ thống RAG\n'
    '- Tham gia thu thập, xử lý và gán nhãn dữ liệu\n'
    '- Đào tạo, tinh chỉnh và đánh giá các mô hình học sâu, mô hình ngôn ngữ lớn\n'
    '- Hợp tác cùng các khối nghiệp vụ để phân tích yêu cầu, đề xuất và triển khai giải pháp AI phù hợp\n'
    '- Đề xuất giải pháp và làm báo cáo cho khách hàng\n'
    '\n'
    'Kỹ năng và kinh nghiệm\n'
    '- Tốt nghiệp Đại học trở lên chuyên ngành CNTT, Khoa học máy tính, Kỹ thuật phần mềm, hệ thống thông tin hoặc các ngành liên quan\n'
    '- Có ít nhất 01 năm kinh nghiệm ở vị trí tương đương\n'
    '- Có kinh nghiệm phát triển ứng dụng web\n'
    '- Có kinh nghiệm dùng và tuỳ biến tối thiểu 01 framework AI Agent như LangChain, LangGraph hoặc các framework RAG tương đương\n'
    '- Ưu tiên ứng viên có kinh nghiệm xây dựng hạ tầng, DevOps cho mô hình học sâu; thiết kế workflow\n'
    '- Ưu tiên ứng viên có kinh nghiệm Docker, CI/CD, Cloud (AWS/GCP)\n'
    '- Có nền tảng kiến thức vững về xử lý dữ liệu, sử dụng thành thạo pandas, numpy\n'
    '- Tư duy logic, phân tích tốt; chủ động và có trách nhiệm cao trong công việc'
)

GHTK_JD = (
    'Mô tả công việc\n'
    '- Phân tích dữ liệu vận hành giao nhận để hỗ trợ các khối kinh doanh ra quyết định\n'
    '- Xây dựng và duy trì dashboard Power BI theo dõi KPI tuần/tháng\n'
    '- Truy vấn, làm sạch và tổng hợp dữ liệu bằng SQL và Python\n'
    '- Phối hợp với đội vận hành và kinh doanh định nghĩa chỉ số đo lường\n'
    '\n'
    'Kỹ năng và kinh nghiệm\n'
    '- Thành thạo SQL và ít nhất một công cụ trực quan hoá (Power BI/Tableau)\n'
    '- Biết sử dụng Python hoặc R để xử lý dữ liệu\n'
    '- Kỹ năng trình bày, viết báo cáo rõ ràng'
)

JOBS = [
    {'title': 'Junior AI Application Dev (Machine Learning, Python, LLM)',
     'company': 'FPT Securities', 'location': 'Hà Nội',
     'description': FPT_JD,
     'skills': 'AI, Python, NoSQL, SQL, LLM, Machine Learning',
     'criteria': {'skills': 50, 'experience': 30, 'education': 20},
     'requirements': [
         {'id': 'R1', 'text': 'Tốt nghiệp Đại học chuyên ngành CNTT hoặc ngành liên quan', 'kind': 'mandatory', 'weight': 25, 'applicable': True},
         {'id': 'R2', 'text': 'Có ít nhất 01 năm kinh nghiệm phát triển ứng dụng', 'kind': 'mandatory', 'weight': 20, 'applicable': True},
         {'id': 'R3', 'text': 'Thành thạo ít nhất 01 ngôn ngữ: Python, TypeScript/JavaScript hoặc C#', 'kind': 'mandatory', 'weight': 20, 'applicable': True},
         {'id': 'R4', 'text': 'Có kinh nghiệm dùng và tuỳ biến framework AI Agent như LangChain, LangGraph hoặc RAG', 'kind': 'preferred', 'weight': 15, 'applicable': True},
         {'id': 'R5', 'text': 'Có kinh nghiệm Docker, CI/CD, Cloud (AWS/GCP)', 'kind': 'preferred', 'weight': 10, 'applicable': True},
         {'id': 'R6', 'text': 'Sử dụng thành thạo pandas, numpy', 'kind': 'preferred', 'weight': 10, 'applicable': True}]},
    {'title': '[HN] Data Analyst (Up to 1000$)',
     'company': 'Giao Hàng Tiết Kiệm', 'location': 'Hà Nội',
     'description': GHTK_JD,
     'skills': 'Data Analysis, R, Python, Power BI, SQL',
     'criteria': {'skills': 40, 'experience': 35, 'education': 25},
     'requirements': []},
]

CANDIDATES = [
    {'name': 'Nguyễn Thị Mai', 'email': 'demo.uv1@recruitai.vn',
     'profile': {'skills': 'Python, FastAPI, Flask, SQL, MongoDB, LangChain, Docker, Git, pandas, numpy',
                 'experience': '1,5 năm phát triển ứng dụng web backend bằng Python (FastAPI/Flask); xây dựng chatbot hỏi đáp nội bộ theo kiến trúc RAG với LangChain; xử lý dữ liệu bằng pandas, numpy.',
                 'education': 'Cử nhân Công nghệ thông tin, Học viện Công nghệ Bưu chính Viễn thông (2020-2024)',
                 'projects': 'Hệ thống hỏi đáp tài liệu nội bộ (RAG với LangChain và vector database); REST API quản lý kho phục vụ 5.000 yêu cầu/ngày.',
                 'certifications': 'AWS Cloud Practitioner'},
     'cv': ['NGUYEN THI MAI',
            'Kỹ năng: Python, FastAPI, Flask, SQL, MongoDB, LangChain, Docker, Git, pandas, numpy',
            'Kinh nghiệm: 1,5 năm phát triển ứng dụng web backend bằng Python (FastAPI/Flask); xây dựng chatbot hỏi đáp nội bộ theo kiến trúc RAG với LangChain; xử lý dữ liệu bằng pandas, numpy.',
            'Học vấn: Cử nhân Công nghệ thông tin, Học viện Công nghệ Bưu chính Viễn thông (2020-2024)',
            'Dự án: Hệ thống hỏi đáp tài liệu nội bộ (RAG với LangChain và vector database); REST API quản lý kho phục vụ 5.000 yêu cầu/ngày.',
            'Chứng chỉ: AWS Cloud Practitioner']},
    {'name': 'Trần Quốc Bảo', 'email': 'demo.uv2@recruitai.vn',
     'profile': {'skills': 'JavaScript, TypeScript, React, Node.js, MySQL',
                 'experience': '8 tháng thực tập frontend React; tham gia bảo trì website bán hàng.',
                 'education': 'Sinh viên năm 4 ngành Khoa học Máy tính',
                 'projects': 'Website đặt đồ ăn bằng React và Node.js.',
                 'certifications': ''},
     'cv': ['TRAN QUOC BAO',
            'Kỹ năng: JavaScript, TypeScript, React, Node.js, MySQL',
            'Kinh nghiệm: 8 tháng thực tập frontend React; tham gia bảo trì website bán hàng.',
            'Học vấn: Sinh viên năm 4 ngành Khoa học Máy tính',
            'Dự án: Website đặt đồ ăn bằng React và Node.js.']},
    {'name': 'Lê Phương Anh', 'email': 'demo.uv3@recruitai.vn',
     'profile': {'skills': 'Python, SQL, Power BI, R, Excel',
                 'experience': '18 tháng phân tích dữ liệu bán hàng; xây dựng dashboard Power BI; làm sạch dữ liệu bằng SQL và Python (pandas).',
                 'education': 'Cử nhân Kinh tế, chuyên ngành Kinh doanh quốc tế',
                 'projects': 'Phân tích hành vi khách hàng cho một chuỗi bán lẻ.',
                 'certifications': 'Microsoft PL-300'},
     'cv': ['LE PHUONG ANH',
            'Kỹ năng: Python, SQL, Power BI, R, Excel',
            'Kinh nghiệm: 18 tháng phân tích dữ liệu bán hàng; xây dựng dashboard Power BI; làm sạch dữ liệu bằng SQL và Python (pandas).',
            'Học vấn: Cử nhân Kinh tế, chuyên ngành Kinh doanh quốc tế',
            'Dự án: Phân tích hành vi khách hàng cho một chuỗi bán lẻ.',
            'Chứng chỉ: Microsoft PL-300']},
]

# (candidate index, job index) — job 1 gets three varied profiles, job 2 gets two.
PLACEMENTS = [(0, 0), (1, 0), (2, 0), (2, 1), (0, 1)]

DEMO_EMAILS = [RECRUITER['email']] + [c['email'] for c in CANDIDATES]


def make_docx(folder, lines):
    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    name = uuid4().hex + '.docx'
    doc.save(Path(folder) / name)
    return name


def clear_demo_data(folder):
    ids = {u.id for u in User.query.filter(User.email.in_(DEMO_EMAILS)).all()}
    if not ids:
        return
    job_ids = [j.id for j in Job.query.filter(Job.owner_id.in_(ids)).all()]
    for a in Application.query.filter(db.or_(Application.candidate_id.in_(ids),
                                             Application.job_id.in_(job_ids))).all():
        db.session.delete(a)
    for r in Resume.query.filter(Resume.owner_id.in_(ids)).all():
        (Path(folder) / r.stored_name).unlink(missing_ok=True)
        db.session.delete(r)
    for j in Job.query.filter(Job.owner_id.in_(ids)).all():
        db.session.delete(j)
    db.session.commit()


def get_or_create_user(role, name, email):
    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(name=name, email=email, role=role)
        user.set_password(PASSWORD)
        db.session.add(user)
        db.session.flush()
    return user


def main():
    app = create_app()
    with app.app_context():
        hr = get_or_create_user('recruiter', RECRUITER['name'], RECRUITER['email'])
        folder = app.config['UPLOAD_FOLDER']
        Path(folder).mkdir(parents=True, exist_ok=True)
        clear_demo_data(folder)

        jobs = []
        for spec in JOBS:
            job = Job(owner_id=hr.id, title=spec['title'], company=spec['company'],
                      location=spec['location'], description=spec['description'],
                      skills=spec['skills'], criteria=spec['criteria'], requirements=spec['requirements'])
            db.session.add(job)
            jobs.append(job)
        db.session.flush()

        for ci, ji in PLACEMENTS:
            c, job = CANDIDATES[ci], jobs[ji]
            user = get_or_create_user('candidate', c['name'], c['email'])
            if not Resume.query.filter_by(owner_id=user.id).first():
                stored = make_docx(folder, c['cv'])
                original = 'CV_' + c['name'].replace(' ', '_') + '.docx'
                resume = Resume(owner_id=user.id, original_name=original, stored_name=stored,
                                text='\n'.join(c['cv']), profile=c['profile'],
                                confirmed=True, consent=True, version=1)
                db.session.add(resume)
                db.session.flush()
            else:
                resume = Resume.query.filter_by(owner_id=user.id).first()
            if not Application.query.filter_by(job_id=job.id, candidate_id=user.id).first():
                db.session.add(Application(job_id=job.id, candidate_id=user.id, resume_id=resume.id,
                                           resume_snapshot={'profile': c['profile'], 'text': '\n'.join(c['cv']),
                                                            'version': 1, 'consent': True, 'filename': resume.original_name}))
        db.session.commit()

        print('Demo seeded. Tai khoan (mat khau chung: %s)' % PASSWORD)
        print('  Nha tuyen dung: %s' % RECRUITER['email'])
        for c in CANDIDATES:
            print('  Ung vien: %s (%s)' % (c['email'], c['name']))
        print('  Jobs: %s' % ' | '.join(j.title for j in jobs))


if __name__ == '__main__':
    main()
