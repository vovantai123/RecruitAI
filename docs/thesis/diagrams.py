"""Render thesis diagrams (architecture, use case, activity flow, ERD) to PNG via Playwright."""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / 'img'
OUT.mkdir(parents=True, exist_ok=True)
CSS = """<style>body{margin:0;background:#fff;font-family:'Times New Roman',serif}
#d{display:inline-block;padding:16px;background:#fff}
text{font-family:'Times New Roman',serif;fill:#111}
.b{fill:#fff;stroke:#111;stroke-width:1.6}.g{fill:#f2f2f2;stroke:#111;stroke-width:1.6}
.l{stroke:#111;stroke-width:1.4;fill:none}.d{stroke:#111;stroke-width:1.2;fill:none;stroke-dasharray:6 4}
</style>"""
DEFS = '<defs><marker id="a" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10z" fill="#111"/></marker></defs>'


def actor(x, y, name, fs=17):
    return (f'<circle cx="{x}" cy="{y}" r="13" class="b"/><line x1="{x}" y1="{y+13}" x2="{x}" y2="{y+52}" class="l"/>'
            f'<line x1="{x-24}" y1="{y+26}" x2="{x+24}" y2="{y+26}" class="l"/><line x1="{x}" y1="{y+52}" x2="{x-20}" y2="{y+82}" class="l"/>'
            f'<line x1="{x}" y1="{y+52}" x2="{x+20}" y2="{y+82}" class="l"/><text x="{x}" y="{y+106}" text-anchor="middle" font-size="{fs}" font-weight="bold">{name}</text>')


def uc(x, y, t, w=230, fs=15, ry=24):
    return f'<ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="{ry}" class="b"/><text x="{x}" y="{y+fs*0.35}" text-anchor="middle" font-size="{fs}">{t}</text>'


def box(x, y, w, h, t, cls='b', fs=15, rx=6):
    lines = t.split('|')
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"/>'
    y0 = y + h / 2 - (len(lines) - 1) * (fs * 0.6) + fs * 0.35
    for i, ln in enumerate(lines):
        s += f'<text x="{x+w/2}" y="{y0 + i*fs*1.2}" text-anchor="middle" font-size="{fs}">{ln}</text>'
    return s


def arrow(x1, y1, x2, y2, cls='l', label=None):
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}" marker-end="url(#a)"/>'
    if label:
        s += f'<text x="{(x1+x2)/2+6}" y="{(y1+y2)/2-6}" font-size="13" font-style="italic">{label}</text>'
    return s


def usecase():
    W, H = 1380, 1040
    s = f'<svg width="{W}" height="{H}">{DEFS}<rect x="250" y="20" width="880" height="{H-40}" class="b" rx="10"/>'
    s += '<text x="690" y="56" text-anchor="middle" font-size="24" font-weight="bold">Hệ thống RecruitAI</text>'
    cand = ['Đăng ký / đăng nhập', 'Tải CV (PDF/DOCX)', 'Trích xuất hồ sơ bằng AI', 'Kiểm tra & xác nhận hồ sơ', 'Tìm kiếm việc làm', 'Theo dõi trạng thái đơn', 'Nộp đơn ứng tuyển']
    rec = ['Đăng / sửa / đóng tin', 'Cấu hình yêu cầu & trọng số', 'Xem hàng đợi ứng viên', 'Xem điểm & bằng chứng AI', 'Phân tích / đánh giá lại', 'Cập nhật trạng thái & ghi chú', 'Tải CV gốc']
    adm = ['Khóa / mở tài khoản', 'Đóng / mở tin tuyển dụng', 'Quản lý danh mục kỹ năng', 'Xem nhật ký thao tác']
    s += actor(120, 300, 'Ứng viên', 21) + actor(1260, 300, 'Nhà tuyển dụng', 21) + actor(1260, 790, 'Quản trị viên', 21)
    for i, t in enumerate(cand):
        y = 110 + i * 72
        s += uc(490, y, t, 360, 19, 28) + f'<line x1="146" y1="350" x2="310" y2="{y}" class="l"/>'
    for i, t in enumerate(rec):
        y = 110 + i * 72
        s += uc(890, y, t, 360, 19, 28) + f'<line x1="1234" y1="350" x2="1070" y2="{y}" class="l"/>'
    for i, t in enumerate(adm):
        y = 690 + i * 72
        s += uc(890, y, t, 360, 19, 28) + f'<line x1="1234" y1="840" x2="1070" y2="{y}" class="l"/>'
    s += uc(490, 760, 'Phân tích AI tự động (hệ thống)', 360, 19, 28)
    s += f'<line x1="490" y1="570" x2="490" y2="730" class="d" marker-end="url(#a)"/><text x="500" y="655" font-size="16" font-style="italic">«include»</text>'
    return s + '</svg>'


def architecture():
    s = f'<svg width="1240" height="560">{DEFS}'
    s += box(40, 200, 200, 130, 'Trình duyệt|(Ứng viên / Nhà tuyển dụng|/ Quản trị viên)', 'g')
    s += '<rect x="320" y="40" width="460" height="480" rx="10" class="b"/><text x="550" y="72" text-anchor="middle" font-size="18" font-weight="bold">Máy chủ Flask (Waitress)</text>'
    s += box(350, 95, 400, 56, 'Blueprints: auth · jobs · candidates|recruitment · admin', 'g')
    s += box(350, 175, 190, 56, 'Jinja2 templates|+ ui.css / app.js')
    s += box(560, 175, 190, 56, 'Flask-Login · CSRF|phân quyền roles()')
    s += box(350, 255, 400, 70, 'Services: documents (pypdf, python-docx)|ai (redact, extract, assess) · requirements|scoring · ranking · baseline (TF-IDF)', fs=14)
    s += box(350, 350, 400, 56, 'SQLAlchemy ORM + Alembic migrations')
    s += box(350, 430, 190, 60, 'SQLite|instance/recruitai.db', 'g')
    s += box(560, 430, 190, 60, 'Thư mục uploads|(CV gốc, riêng tư)', 'g')
    s += box(1000, 230, 220, 110, 'Dịch vụ AI ngoài|API tương thích OpenAI|(model combo)', 'g')
    s += arrow(240, 250, 320, 250) + arrow(320, 285, 240, 285) + '<text x="258" y="242" font-size="13" font-style="italic">HTTP</text><text x="258" y="306" font-size="13" font-style="italic">HTML</text>'
    s += arrow(750, 270, 1000, 270) + arrow(1000, 320, 750, 320) + '<text x="790" y="262" font-size="13" font-style="italic">JSON (đã ẩn PII)</text><text x="790" y="342" font-size="13" font-style="italic">kết quả + trích dẫn</text>'
    s += arrow(550, 406, 445, 430) + arrow(550, 406, 655, 430)
    return s + '</svg>'


def activity():
    s = f'<svg width="1090" height="1020">{DEFS}'
    s += '<text x="250" y="30" text-anchor="middle" font-size="18" font-weight="bold">Ứng viên</text><text x="750" y="30" text-anchor="middle" font-size="18" font-weight="bold">Hệ thống / Nhà tuyển dụng</text><line x1="500" y1="10" x2="500" y2="1170" class="d"/>'
    s += '<circle cx="250" cy="65" r="13" fill="#111"/>'
    steps = [
        (250, 100, 'Tải CV (PDF / DOCX)'), (750, 100, 'Đọc văn bản, kiểm tra kích thước,|định dạng, giới hạn 40.000 ký tự'),
        (250, 200, 'Đồng ý gửi AI → yêu cầu trích xuất'), (750, 200, 'Ẩn PII → gọi AI trích xuất|→ kiểm tra trích dẫn nằm trong CV'),
        (250, 300, 'Kiểm tra, sửa và xác nhận hồ sơ'), (250, 400, 'Chọn tin, chọn CV → Gửi ứng tuyển'),
        (750, 400, 'Lưu bản chụp hồ sơ (snapshot)|+ ghi nhật ký'), (750, 500, 'Ẩn PII → AI đánh giá từng yêu cầu|(met / not_met / unknown)'),
        (750, 660, 'Kiểm tra cấu trúc & trích dẫn|CV, JD; tính khoảng điểm'), (750, 760, 'Nhà tuyển dụng xem hàng đợi,|điểm và bằng chứng'),
        (750, 860, 'Chọn trạng thái + ghi chú|→ Lưu quyết định'), (250, 860, 'Xem trạng thái và ghi chú|trên trang đơn'),
    ]
    for x, y, t in steps:
        s += box(x - 170, y, 340, 62, t, fs=14, rx=18)
    s += '<polygon points="750,575 800,600 750,625 700,600" class="b"/>'
    flows = [(250, 78, 250, 100), (420, 131, 580, 131), (580, 150, 420, 210), (250, 262, 250, 300), (420, 231, 580, 231),
             (580, 250, 420, 310), (250, 362, 250, 400), (420, 431, 580, 431), (750, 462, 750, 500), (750, 625, 750, 660), (750, 722, 750, 760),
             (750, 822, 750, 860), (580, 891, 420, 891)]
    for f in flows:
        s += arrow(*f)
    s += '<text x="560" y="604" font-size="13" font-style="italic">AI phản hồi hợp lệ?</text>'
    s += box(950, 640, 130, 60, 'Lưu lỗi,|cho phép|đánh giá lại', fs=12)
    s += '<path d="M800 600 H1015 V640" class="l" marker-end="url(#a)"/><text x="815" y="592" font-size="13">Không</text>'
    s += '<text x="758" y="646" font-size="13">Có</text>'
    s += '<circle cx="250" cy="980" r="14" class="b"/><circle cx="250" cy="980" r="8" fill="#111"/>' + arrow(250, 922, 250, 965)
    return s + '</svg>'


def erd():
    tables = {
        'user': (40, 40, ['PK id', 'name', 'email (unique)', 'password_hash', 'role', 'active']),
        'job': (420, 40, ['PK id', 'FK owner_id → user', 'title, company, location', 'description, skills', 'criteria (JSON)', 'requirements (JSON)', 'status, version', 'created_at']),
        'resume': (40, 360, ['PK id', 'FK owner_id → user', 'original_name, stored_name', 'text', 'profile (JSON)', 'extraction (JSON)', 'confirmed, consent', 'version, created_at']),
        'application': (420, 400, ['PK id', 'FK job_id → job', 'FK candidate_id → user', 'FK resume_id → resume', 'resume_snapshot (JSON)', 'status, note', 'created_at']),
        'analysis': (800, 400, ['PK id', 'FK application_id', 'jd_snapshot (JSON)', 'cv_snapshot (JSON)', 'model, prompt_version', 'status, result (JSON)', 'error, created_at']),
        'audit_event': (800, 40, ['PK id', 'FK actor_id → user', 'action', 'target', 'created_at']),
        'skill': (800, 250, ['PK id', 'name (unique)']),
    }
    s = f'<svg width="1120" height="720">{DEFS}'
    pos = {}
    for name, (x, y, cols) in tables.items():
        h = 34 + 24 * len(cols)
        pos[name] = (x, y, 290, h)
        s += f'<rect x="{x}" y="{y}" width="290" height="{h}" class="b"/><rect x="{x}" y="{y}" width="290" height="32" class="g"/>'
        s += f'<text x="{x+145}" y="{y+22}" text-anchor="middle" font-size="16" font-weight="bold">{name}</text>'
        for i, c in enumerate(cols):
            weight = 'font-weight="bold"' if c.startswith('PK') else ''
            s += f'<text x="{x+10}" y="{y+54+24*i}" font-size="14" {weight}>{c}</text>'
    rels = [((330, 100), (420, 100), '1', 'n'), ((185, 218), (185, 360), '1', 'n'), ((330, 160), (420, 470), '1', 'n'),
            ((330, 470), (420, 520), '1', 'n'), ((565, 266), (565, 400), '1', 'n'), ((710, 470), (800, 470), '1', 'n'),
            ]
    for (x1, y1), (x2, y2), a, b in rels:
        s += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="l"/>'
        s += f'<text x="{x1+6}" y="{y1-5}" font-size="13">{a}</text><text x="{x2-16}" y="{y2-5}" font-size="13">{b}</text>'
    s += '<path d="M185 40 V18 H945 V40" class="l"/><text x="192" y="34" font-size="13">1</text><text x="952" y="34" font-size="13">n</text>'
    return s + '</svg>'


def scoring():
    s = f'<svg width="1000" height="230">{DEFS}'
    items = [('JD → danh sách|yêu cầu + trọng số', 20), ('AI trả trạng thái|met / not_met / unknown', 215),
             ('Backend kiểm tra|trích dẫn CV & JD', 410), ('Chuẩn hóa trọng số|yêu cầu áp dụng → 100', 605),
             ('Cận dưới = Σ met|Cận trên = dưới + Σ unknown', 800)]
    for t, x in items:
        s += box(x, 70, 180, 80, t, 'b', 14)
    for x in (200, 395, 590, 785):
        s += arrow(x, 110, x + 15, 110)
    s += '<text x="500" y="195" text-anchor="middle" font-size="14" font-style="italic">Điểm tổng chỉ hiển thị khi không còn yêu cầu “unknown”; ngược lại hiển thị khoảng [dưới – trên].</text>'
    return s + '</svg>'


def ell(x, y, t, w=260, fs=15):
    """Use-case ellipse with optional multi-line label (lines split by '|')."""
    lines = t.split('|')
    ry = fs * 1.5 if len(lines) == 1 else fs * 2.1
    s = f'<ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="{ry}" class="b"/>'
    y0 = y + fs * 0.35 - (len(lines) - 1) * fs * 0.55
    for i, ln in enumerate(lines):
        s += f'<text x="{x}" y="{y0 + i*fs*1.1}" text-anchor="middle" font-size="{fs}">{ln}</text>'
    return s


def uc_detail(system, left, cases, extras=(), right=None):
    """Detailed use-case diagram.
    left:   [(actor name, [case indices])]
    cases:  main use cases (middle column)
    extras: [(label, row, kind, [case indices])] – kind 'include' (case → extra) or 'extend' (extra → case)
    right:  (actor name, [extra indices]) secondary actor linked to extras
    """
    gap, top = 100, 120
    n = len(cases)
    H = top + (n - 1) * gap + 110
    W = 1160
    MX, MW, EX, EW = 430, 340, 815, 290          # main / extra ellipse centres and widths
    ys = [top + i * gap for i in range(n)]
    s = f'<svg width="{W}" height="{H}">{DEFS}<rect x="225" y="20" width="760" height="{H-40}" class="b" rx="10"/>'
    s += f'<text x="605" y="58" text-anchor="middle" font-size="23" font-weight="bold">{system}</text>'
    for i, c in enumerate(cases):
        s += ell(MX, ys[i], c, MW, 20)
    k = len(left)
    for j, (name, idx) in enumerate(left):
        ay = (H / (k + 1)) * (j + 1) - 60
        s += actor(100, ay, name, 21)
        for i in idx:
            s += f'<line x1="126" y1="{ay+30}" x2="{MX - MW/2}" y2="{ys[i]}" class="l"/>'
    epos = []
    for label, row, kind, idx in extras:
        ey = top + row * gap
        epos.append(ey)
        s += ell(EX, ey, label, EW, 17)
        x1, x2 = MX + MW / 2, EX - EW / 2
        for i in idx:
            if kind == 'include':
                s += f'<line x1="{x1}" y1="{ys[i]}" x2="{x2}" y2="{ey}" class="d" marker-end="url(#a)"/>'
            else:
                s += f'<line x1="{x2}" y1="{ey}" x2="{x1}" y2="{ys[i]}" class="d" marker-end="url(#a)"/>'
            mx, my = (x1 + x2) / 2, (ys[i] + ey) / 2
            s += (f'<text x="{mx}" y="{my - 7}" text-anchor="middle" font-size="15" font-style="italic" '
                  f'stroke="#fff" stroke-width="5" paint-order="stroke">«{kind}»</text>')
    if right:
        name, idx = right
        ay = (sum(epos[i] for i in idx) / len(idx)) - 45
        s += actor(1075, ay, name, 21)
        for i in idx:
            s += f'<line x1="1049" y1="{ay+30}" x2="{EX + EW/2}" y2="{epos[i]}" class="l"/>'
    return s + '</svg>'


def uc_auth():
    return uc_detail('Đăng ký và đăng nhập', [('Khách', [0]), ('Người dùng', [1, 2])],
                     ['Đăng ký tài khoản', 'Đăng nhập', 'Đăng xuất'],
                     [('Kiểm tra họ tên, email,|vai trò, mật khẩu', 0, 'include', [0]),
                      ('Kiểm tra mật khẩu và|trạng thái tài khoản', 1, 'include', [1])])


def uc_resume():
    return uc_detail('Quản lý hồ sơ CV', [('Ứng viên', [0, 1, 2, 3, 4, 5])],
                     ['Tải CV lên (PDF / DOCX)', 'Xem văn bản đã đọc', 'Trích xuất hồ sơ bằng AI',
                      'Sửa và xác nhận hồ sơ', 'Tải xuống CV gốc', 'Xóa CV'],
                     [('Kiểm tra định dạng,|kích thước, số trang', 0, 'include', [0]),
                      ('Ẩn PII, gọi AI và|kiểm tra trích dẫn', 2, 'include', [2]),
                      ('Kiểm tra CV chưa|gắn với đơn ứng tuyển', 5, 'include', [5])],
                     ('Dịch vụ AI', [1]))


def uc_apply():
    return uc_detail('Tìm việc và nộp đơn ứng tuyển', [('Khách', [0, 1]), ('Ứng viên', [0, 1, 2, 3, 4])],
                     ['Tìm kiếm tin tuyển dụng', 'Xem chi tiết tin', 'Nộp đơn ứng tuyển',
                      'Theo dõi trạng thái đơn', 'Xem kết quả đối chiếu'],
                     [('Chọn CV đã xác nhận', 1.5, 'include', [2]),
                      ('Phân tích AI tự động|(nếu có đồng ý)', 3, 'extend', [2])],
                     ('Dịch vụ AI', [1]))


def uc_job():
    return uc_detail('Quản lý tin tuyển dụng', [('Nhà tuyển dụng', [0, 1, 2, 3])],
                     ['Đăng tin tuyển dụng mới', 'Chỉnh sửa tin tuyển dụng', 'Đóng tin tuyển dụng', 'Xem chi tiết tin'],
                     [('Cấu hình yêu cầu|và trọng số', 0.5, 'include', [0, 1]),
                      ('Kiểm tra quyền sở hữu,|tăng phiên bản JD', 2, 'include', [2])])


def uc_review():
    return uc_detail('Xử lý hồ sơ ứng tuyển', [('Nhà tuyển dụng', [0, 1, 2, 3, 4, 5])],
                     ['Xem hàng đợi ứng viên', 'Tìm kiếm, lọc hồ sơ', 'Xem điểm và bằng chứng',
                      'Yêu cầu phân tích lại', 'Cập nhật trạng thái, ghi chú', 'Tải CV gốc của ứng viên'],
                     [('Xếp hạng trong từng tin|(kết quả còn hiệu lực)', 0, 'include', [0]),
                      ('Gọi AI và kiểm tra|trích dẫn CV, JD', 3, 'include', [3]),
                      ('Ghi nhật ký thao tác', 4.5, 'include', [4, 5])],
                     ('Dịch vụ AI', [1]))


def uc_admin():
    return uc_detail('Quản trị hệ thống', [('Quản trị viên', [0, 1, 2, 3, 4])],
                     ['Xem tổng quan hệ thống', 'Khóa / mở tài khoản', 'Đóng / mở tin tuyển dụng',
                      'Thêm / xóa kỹ năng', 'Xem nhật ký thao tác'],
                     [('Ghi nhật ký thao tác', 2, 'include', [1, 2, 3])])


def mvc():
    s = f'<svg width="1180" height="430">{DEFS}'
    s += box(30, 170, 190, 90, 'Trình duyệt|(người dùng)', 'g')
    s += box(390, 170, 240, 90, 'Controller|(blueprint, hàm route)', 'b', 16)
    s += box(740, 30, 240, 80, 'Model|(lớp SQLAlchemy)', 'b', 16)
    s += box(1030, 35, 130, 70, 'CSDL|SQLite', 'g')
    s += box(740, 320, 240, 80, 'View|(template Jinja2)', 'b', 16)
    s += arrow(220, 205, 390, 205) + '<text x="240" y="195" font-size="13" font-style="italic">1. Yêu cầu HTTP</text>'
    s += arrow(600, 170, 740, 60) + '<text x="590" y="100" font-size="13" font-style="italic">2. Gọi model</text>'
    s += arrow(980, 60, 1030, 60) + arrow(1030, 88, 980, 88) + '<text x="985" y="130" font-size="13" font-style="italic">3. Truy vấn SQL</text>'
    s += arrow(760, 110, 630, 190) + '<text x="712" y="160" font-size="13" font-style="italic">4. Dữ liệu</text>'
    s += arrow(630, 245, 760, 320) + '<text x="712" y="275" font-size="13" font-style="italic">5. Dữ liệu cho view</text>'
    s += '<path d="M740 380 H125 V260" class="l" marker-end="url(#a)"/>'
    s += '<text x="330" y="372" font-size="13" font-style="italic">6. Trang HTML trả về trình duyệt</text>'
    return s + '</svg>'


def llm_flow():
    s = f'<svg width="1120" height="400">{DEFS}'
    top = [('Văn bản CV / JD', 20), ('Ẩn thông tin|cá nhân (PII)', 230), ('Prompt hệ thống|+ dữ liệu', 440), ('API LLM|(model combo)', 650), ('JSON kết quả|(temperature = 0)', 860)]
    for t, x in top:
        s += box(x, 40, 180, 74, t, 'g' if x in (20, 650) else 'b', 15)
    for x in (200, 410, 620, 830):
        s += arrow(x, 77, x + 30, 77)
    # network / malformed-JSON retry loop around the API call (completion: at most 3 attempts)
    s += box(560, 160, 270, 64, 'Lỗi mạng hoặc JSON hỏng:|gửi lại, tối đa 3 lần thử', 'b', 14)
    s += arrow(700, 114, 700, 160) + arrow(780, 160, 780, 114)
    s += '<text x="655" y="142" font-size="13" font-style="italic">lỗi</text><text x="788" y="142" font-size="13" font-style="italic">gửi lại</text>'
    # validation of the parsed JSON (no resend)
    s += box(830, 270, 280, 74, 'Kiểm tra lược đồ JSON|và trích dẫn nguyên văn', 'b', 15)
    s += arrow(970, 114, 970, 270)
    s += box(470, 270, 260, 74, 'Hợp lệ: lưu kết quả,|hiển thị kèm bằng chứng', 'b', 14)
    s += box(20, 270, 360, 74, 'Báo lỗi, không lưu kết quả (không gửi lại);|lưu vết lỗi, cho phép đánh giá lại', 'b', 14)
    s += arrow(830, 307, 730, 307, label='Có')
    s += '<path d="M970 344 V385 H200 V344" class="l" marker-end="url(#a)"/>'
    s += '<text x="575" y="379" font-size="13" font-style="italic">Không hợp lệ</text>'
    s += '<path d="M560 192 H120 V270" class="l" marker-end="url(#a)"/>'
    s += '<text x="300" y="184" font-size="13" font-style="italic">vẫn lỗi sau 3 lần thử</text>'
    return s + '</svg>'


DIAGRAMS = {'d_architecture': architecture, 'd_usecase': usecase, 'd_activity': activity, 'd_erd': erd, 'd_scoring': scoring,
            'd_mvc': mvc, 'd_llm': llm_flow, 'd_uc_auth': uc_auth, 'd_uc_resume': uc_resume, 'd_uc_apply': uc_apply,
            'd_uc_job': uc_job, 'd_uc_review': uc_review, 'd_uc_admin': uc_admin}

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    page = b.new_page(device_scale_factor=2)
    for name, fn in DIAGRAMS.items():
        page.set_content(f'<html><head><meta charset="utf-8">{CSS}</head><body><div id="d">{fn()}</div></body></html>')
        page.locator('#d').screenshot(path=str(OUT / f'{name}.png'))
    b.close()
print('diagrams:', list(DIAGRAMS))
