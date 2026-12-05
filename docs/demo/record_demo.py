"""Quay video demo chức năng RecruitAI (≤ 5 phút) bằng Playwright, có phụ đề tiếng Việt trên màn hình.

Chạy trên BẢN SAO cơ sở dữ liệu và thư mục uploads (máy chủ Waitress riêng ở cổng 5001), gọi dịch vụ AI thật;
CSDL demo thật không bị thay đổi; email không thuộc tài khoản demo/kiểm thử được ẩn trong bản sao. Kết quả: docs/deliverables/demo/RecruitAI_demo_VoVanTai.webm (YouTube nhận .webm)
và tệp .txt ghi mốc thời gian từng bước (để biết đoạn nào là thời gian chờ AI).

Chạy (từ thư mục gốc dự án): .venv\\Scripts\\python.exe docs\\demo\\record_demo.py
"""
import json
import re
import shutil
import sqlite3
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.stdout.reconfigure(encoding='utf-8')
OUT = ROOT / 'docs' / 'deliverables' / 'demo' / 'RecruitAI_demo_VoVanTai.webm'
CV = ROOT / 'test-data' / 'CV_Nguyen_Thi_Mai_Test.docx'
PASSWORD = re.search(r'PASSWORD\s*=\s*["\'](.+?)["\']', (ROOT / 'scripts' / 'seed_demo.py').read_text(encoding='utf-8'))[1]
BASE = 'http://127.0.0.1:5001'
JOB = 9

CAPTION_JS = """
window.__cap = (t) => {
  try { sessionStorage.setItem('__cap', t); } catch (e) {}
  let el = document.getElementById('__cap');
  if (!el) {
    el = document.createElement('div'); el.id = '__cap';
    Object.assign(el.style, {position: 'fixed', left: '50%', bottom: '26px', transform: 'translateX(-50%)',
      maxWidth: '1120px', padding: '12px 24px', background: 'rgba(17,24,39,.9)', color: '#fff',
      font: '600 21px/1.4 "Segoe UI", Arial, sans-serif', borderRadius: '10px', zIndex: 2147483647,
      textAlign: 'center', boxShadow: '0 6px 24px rgba(0,0,0,.3)', pointerEvents: 'none'});
    (document.body || document.documentElement).appendChild(el);
  }
  el.textContent = t;
};
document.addEventListener('DOMContentLoaded', () => {
  let t = null; try { t = sessionStorage.getItem('__cap'); } catch (e) {}
  if (t) window.__cap(t);
});
"""

CARD = """<html><body style="margin:0;height:100vh;display:flex;align-items:center;justify-content:center;
background:#1f2937;color:#fff;font-family:'Segoe UI',Arial,sans-serif;text-align:center">
<div><div style="font-size:54px;font-weight:700;letter-spacing:1px">{title}</div>
<div style="font-size:26px;margin-top:18px;opacity:.9">{sub}</div>
<div style="font-size:20px;margin-top:28px;opacity:.75">{foot}</div></div></body></html>"""


def start_server(work):
    db = work / 'demo.db'
    src = sqlite3.connect(f'file:{(ROOT / "instance" / "recruitai.db").as_posix()}?mode=ro', uri=True)
    dst = sqlite3.connect(db); src.backup(dst)
    # Video được đăng lên YouTube: ẩn email thật (ngoài tài khoản demo/kiểm thử) trong BẢN SAO trước khi quay.
    dst.execute("UPDATE user SET email = 'an-danh-' || id || '@example.test' WHERE email NOT LIKE '%@recruitai.vn' "
                "AND email NOT LIKE '%@example.test' AND email NOT LIKE '%@example.com'")
    dst.commit(); dst.close(); src.close()
    shutil.copytree(ROOT / 'instance' / 'uploads', work / 'uploads')
    from recruitai import create_app
    from waitress import create_server
    app = create_app({'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + db.as_posix(), 'UPLOAD_FOLDER': str(work / 'uploads')})
    srv = create_server(app, host='127.0.0.1', port=5001, threads=4)

    def serve():
        try:
            srv.run()
        except (OSError, ValueError):  # vòng lặp báo lỗi khi socket bị đóng lúc quay xong
            pass
    threading.Thread(target=serve, daemon=True).start()
    time.sleep(1)
    return srv


def main():
    from playwright.sync_api import sync_playwright
    work = Path(tempfile.mkdtemp(prefix='recruitai_demo_'))
    srv = start_server(work)
    marks = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome', slow_mo=80)
            ctx = browser.new_context(viewport={'width': 1280, 'height': 720}, locale='vi-VN',
                                      record_video_dir=str(work / 'video'), record_video_size={'width': 1280, 'height': 720})
            ctx.add_init_script(CAPTION_JS)
            page = ctx.new_page()
            t0 = time.time()
            page.set_default_timeout(240_000)
            page.set_default_navigation_timeout(240_000)

            def mark(label):
                marks.append((round(time.time() - t0, 1), label)); print(f'{marks[-1][0]:7.1f}s  {label}', flush=True)

            def cap(text, wait=0):
                page.evaluate('t => window.__cap(t)', text)
                if wait:
                    page.wait_for_timeout(int(wait * 1000))

            def go(path, text, wait=3):
                page.goto(BASE + path); mark(path); cap(text, wait)

            def submit(target):
                """Bấm nút gửi form và chờ trang kết quả tải xong (kể cả khi máy chủ phải chờ AI)."""
                with page.expect_navigation(wait_until='load'):
                    (page.locator(target) if isinstance(target, str) else target).click()

            def scroll(px, wait=1.5):
                page.mouse.move(640, 300); page.mouse.wheel(0, px); page.wait_for_timeout(int(wait * 1000))

            def show(target, text=None, wait=3, offset=90):
                """Cuộn mượt tới phần tử (cách mép trên `offset` px), đổi phụ đề rồi dừng để người xem kịp đọc."""
                el = (page.locator(target) if isinstance(target, str) else target).first
                el.evaluate('(e, off) => window.scrollTo({top: e.getBoundingClientRect().top + window.scrollY - off,'
                            ' behavior: "smooth"})', offset)
                page.wait_for_timeout(900)
                if text:
                    cap(text)
                page.wait_for_timeout(int(wait * 1000))

            def login(email, password, text):
                go('/auth/login', text, 1)
                page.locator('input[name=email]').press_sequentially(email, delay=20)
                page.fill('input[name=password]', password)
                submit('form button:has-text("Đăng nhập")')

            def logout():
                submit('header button:has-text("Đăng xuất")')

            # 0. giới thiệu
            page.set_content(CARD.format(title='RecruitAI', sub='Hệ thống tuyển dụng thông minh ứng dụng AI trong phân tích CV',
                                         foot='Video demo chức năng · Đồ án tốt nghiệp · Võ Văn Tài – Lớp 21CT4'))
            mark('intro'); page.wait_for_timeout(4500)

            # 1. khách: trang chủ, tìm việc
            go('/', 'Trang chủ: AI hỗ trợ đối chiếu hồ sơ có bằng chứng – con người ra quyết định', 4)
            scroll(450, 2.5)
            go('/jobs', 'Khách tìm việc theo vị trí, kỹ năng, công ty hoặc địa điểm', 1.5)
            page.locator('input[name=q]').press_sequentially('Python', delay=70)
            with page.expect_navigation(wait_until='load'):
                page.keyboard.press('Enter')
            cap('Kết quả tìm kiếm các tin tuyển dụng đang mở', 3)

            # 2. ứng viên: đăng ký, đăng nhập
            pw = 'DemoVideo!2026'
            email = f'ungvien.demo{int(time.time()) % 100000}@example.test'
            go('/auth/register', 'Ứng viên tạo tài khoản và chọn vai trò “Ứng viên”', 1)
            page.locator('input[name=name]').press_sequentially('Nguyễn Văn Demo', delay=35)
            page.locator('input[name=email]').press_sequentially(email, delay=15)
            page.fill('input[name=password]', pw)
            page.select_option('select[name=role]', 'candidate')
            page.wait_for_timeout(700)
            submit('form button:has-text("Tạo tài khoản")'); mark('registered')
            cap('Tạo tài khoản thành công → đăng nhập', 1)
            page.locator('input[name=email]').press_sequentially(email, delay=15)
            page.fill('input[name=password]', pw)
            submit('form button:has-text("Đăng nhập")')
            cap('Không gian làm việc của ứng viên', 3)

            # 3. tải CV, AI trích xuất, xác nhận
            go('/candidates/resumes', 'Ứng viên tải CV dạng PDF hoặc DOCX', 2)
            page.set_input_files('input[name=file]', str(CV)); page.wait_for_timeout(1200)
            submit('button:has-text("Tải lên & kiểm tra")'); mark('uploaded')
            cap('Hệ thống đọc văn bản từ CV để ứng viên tự kiểm tra trước khi dùng', 4)
            extract_form = page.locator('form[action$="/extract"]')
            extract_form.scroll_into_view_if_needed()
            extract_form.locator('input[name=consent]').check()
            cap('Ứng viên đồng ý → AI trích xuất hồ sơ chuyên môn (email, số điện thoại được ẩn trước khi gửi)', 1.5)
            mark('AI extract start')
            submit(extract_form.locator('button'))
            mark('AI extract done')
            if not page.locator('textarea[name=skills]').input_value().strip():  # dịch vụ AI lỗi tạm thời: thử lại 1 lần
                page.locator('form[action$="/extract"] input[name=consent]').check()
                mark('AI extract retry'); submit('form[action$="/extract"] button'); mark('AI extract retry done')
            if page.locator('textarea[name=skills]').input_value().strip():
                cap('AI đã trích xuất xong hồ sơ chuyên môn từ CV', 2)
                evidence = 'summary:has-text("Bằng chứng trích xuất")'
                show(evidence, None, 0.3)
                page.click(evidence)  # mở mục bằng chứng rồi cuộn lên để thấy nội dung vừa mở
                show(evidence, 'Mỗi giá trị AI trích xuất đều kèm câu trích nguyên văn từ CV làm bằng chứng', 5.5, offset=80)
                show('textarea[name=skills]', 'AI điền sẵn các mục chuyên môn – ứng viên kiểm tra và sửa nếu cần', 3.5, offset=200)
            else:
                page.fill('textarea[name=skills]', 'Python, FastAPI, Flask, SQL, LangChain, pandas, numpy')
                cap('Dịch vụ AI chưa phản hồi – ứng viên vẫn có thể tự nhập thông tin chuyên môn', 3)
            confirm = page.locator('form:has(button:has-text("Xác nhận & lưu hồ sơ"))')
            show(confirm.locator('button'), None, 0.5, offset=420)
            confirm.locator('input[name=consent]').check()
            cap('Ứng viên chỉnh sửa nếu cần, đồng ý chia sẻ khi ứng tuyển và xác nhận hồ sơ', 2)
            submit(confirm.locator('button:has-text("Xác nhận & lưu hồ sơ")'))
            cap('Hồ sơ đã được xác nhận, sẵn sàng để ứng tuyển', 3)

            # 4. nộp đơn → AI tự đánh giá theo từng yêu cầu
            go(f'/jobs/{JOB}', 'Ứng viên xem tin tuyển dụng, chọn CV đã xác nhận và gửi ứng tuyển', 3)
            scroll(300, 1.5)
            page.locator('button:has-text("Gửi ứng tuyển")').scroll_into_view_if_needed()
            cap('Gửi ứng tuyển → hệ thống tự đánh giá mức đáp ứng từng yêu cầu của tin (chờ AI xử lý)', 1)
            mark('AI assess start')
            submit('button:has-text("Gửi ứng tuyển")')
            mark('AI assess done')
            aid = re.search(r'/recruitment/applications/(\d+)', page.url)[1]
            cap('Ứng viên theo dõi trạng thái đơn ứng tuyển', 3)
            logout()

            # 5. nhà tuyển dụng
            login('demo.ntd@recruitai.vn', PASSWORD, 'Nhà tuyển dụng đăng nhập')
            cap('Không gian làm việc của nhà tuyển dụng', 3)
            go(f'/jobs/{JOB}/edit', 'Tin tuyển dụng gồm các yêu cầu bắt buộc / ưu tiên, mỗi yêu cầu có trọng số', 1.5)
            show('.requirement-editor', None, 4.5)
            go(f'/recruitment/applications?job={JOB}', 'Hàng đợi ứng viên của tin, xếp theo điểm đối sánh có bằng chứng', 4)
            show('text=Nguyễn Văn Demo', 'Hồ sơ vừa nộp đã có điểm / khoảng điểm do AI đối chiếu', 3, offset=320)
            go(f'/recruitment/applications/{aid}', 'Chi tiết đơn ứng tuyển – biên bản đối chiếu có bằng chứng', 2.5)
            if page.locator('.score-hero').count() == 0:  # lần tự phân tích lỗi: nhà tuyển dụng bấm phân tích lại
                cap('Lần tự phân tích chưa có kết quả – nhà tuyển dụng bấm phân tích lại', 1)
                mark('AI reanalyze start'); submit('form[action$="/analyze"] button'); mark('AI reanalyze done')
            show('.score-hero', 'Điểm có trọng số; yêu cầu chưa đủ thông tin tạo khoảng điểm, không bị coi là không đạt', 5, offset=200)
            reqs = page.locator('section.req')
            for i, (text, wait) in enumerate([('Mỗi yêu cầu có trạng thái, lời giải thích và câu trích nguyên văn từ CV', 4.5),
                                              (None, 3.5), (None, 3)]):
                if reqs.count() > i * 2:
                    show(reqs.nth(i * 2), text, wait)
            status = page.locator('select[name=status]')
            show(status, None, 0.8, offset=220)
            status.select_option('interview')
            page.locator('textarea[name=note]').press_sequentially('Mời bạn phỏng vấn lúc 9h sáng thứ Hai tại văn phòng công ty.', delay=12)
            cap('Nhà tuyển dụng tự ra quyết định – AI không tự động loại hồ sơ', 1.5)
            submit('button:has-text("Lưu quyết định")')
            cap('Đã lưu quyết định “Mời phỏng vấn” kèm ghi chú cho ứng viên', 3)
            logout()

            # 6. ứng viên xem kết quả
            login(email, pw, 'Ứng viên đăng nhập lại để xem kết quả')
            go(f'/recruitment/applications/{aid}', 'Ứng viên thấy trạng thái “Mời phỏng vấn” và ghi chú của nhà tuyển dụng', 5)
            logout()

            # 7. quản trị viên
            login('demo.admin@recruitai.vn', PASSWORD, 'Quản trị viên đăng nhập')
            go('/admin', 'Quản trị viên khóa / mở tài khoản người dùng', 3)
            show('h2:has-text("Tin tuyển dụng")', 'Đóng / mở tin tuyển dụng và quản lý danh mục kỹ năng', 3)
            show('h2:has-text("Nhật ký gần nhất")', 'Nhật ký ghi lại các thao tác vừa thực hiện: nộp đơn, phân tích AI, đổi trạng thái…', 5)

            # 8. kết thúc
            page.evaluate('() => { try { sessionStorage.removeItem("__cap") } catch (e) {} }')
            page.set_content(CARD.format(title='Cảm ơn quý thầy cô đã theo dõi', sub='RecruitAI – bằng chứng trước, điểm số sau',
                                         foot='Võ Văn Tài · MSSV 2151220211 · Lớp 21CT4 · Khoa Công nghệ Thông tin – Trường ĐH Kiến trúc Đà Nẵng'))
            page.wait_for_timeout(4000); mark('end')
            video = page.video
            ctx.close(); browser.close()
            OUT.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(video.path(), OUT)
            OUT.with_suffix('.txt').write_text('\n'.join(f'{s:7.1f}s  {label}' for s, label in marks), encoding='utf-8')
    finally:
        srv.close()
    print(f'Đã lưu video: {OUT} ({OUT.stat().st_size // 1024} KB), dài khoảng {marks[-1][0]:.0f} giây')
    print(json.dumps(marks, ensure_ascii=False))


if __name__ == '__main__':
    main()
