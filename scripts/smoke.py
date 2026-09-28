"""Real Chromium + HTTP + SQLite workflow with explicitly synthetic data.
Does not invoke live AI unless --live-ai is explicitly supplied.
"""
import argparse
import json
import secrets
import sys
from io import BytesIO
from pathlib import Path
from datetime import datetime, timezone
import requests
from docx import Document
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--live-ai',action='store_true'); args=parser.parse_args()
    base='http://127.0.0.1:5000'; stamp=datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')
    password=secrets.token_urlsafe(20)
    out=ROOT/'docs'/'evidence'; out.mkdir(exist_ok=True)
    errors=[]; checks=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        context=browser.new_context(viewport={'width':1440,'height':1000})
        page=context.new_page(); page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.goto(base); page.screenshot(path=str(out/'desktop-home.png'),full_page=True)
        def register(email,role):
            page.goto(base+'/auth/register'); page.locator('[name=name]').fill('Dữ liệu tổng hợp / Smoke')
            page.locator('[name=email]').fill(email); page.locator('[name=password]').fill(password); page.locator('[name=role]').select_option(role)
            page.get_by_role('button',name='Tạo tài khoản').click()
        def login(email):
            page.goto(base+'/auth/login'); page.locator('[name=email]').fill(email); page.locator('[name=password]').fill(password)
            page.get_by_role('button',name='Đăng nhập →',exact=True).click(); page.wait_for_url('**/dashboard')
        def logout(): page.get_by_role('button',name='Đăng xuất').click()
        hr=f'smoke-hr-{stamp}@example.test'; candidate=f'smoke-candidate-{stamp}@example.test'
        register(hr,'recruiter'); login(hr)
        page.goto(base+'/jobs/new')
        for key,value in {'title':'[MÔ PHỎNG] Python Backend Engineer','company':'[MÔ PHỎNG] RecruitAI Lab','location':'Từ xa','description':'DỮ LIỆU TỔNG HỢP ĐỂ KIỂM THỬ. Xây dựng REST API bằng Python Flask, SQL và kiểm thử pytest. Kinh nghiệm phát triển backend 2 năm. Học vấn CNTT hoặc năng lực tương đương.','skills':'Python, Flask, SQL, pytest'}.items(): page.locator(f'[name={key}]').fill(value)
        page.get_by_role('button',name='Lưu vị trí').click(); page.wait_for_url('**/jobs/*'); job_url=page.url
        checks.append('recruiter registered; job persisted'); logout()
        register(candidate,'candidate'); login(candidate)
        doc=Document(); doc.add_paragraph('DỮ LIỆU TỔNG HỢP, KHÔNG PHẢI CV THẬT. Python Flask SQL pytest. 3 years building REST APIs. Bachelor Computer Science. Project: recruitment API with SQL and automated tests.')
        stream=BytesIO(); doc.save(stream)
        page.goto(base+'/candidates/resumes'); page.locator('[type=file]').set_input_files({'name':'synthetic-cv.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','buffer':stream.getvalue()})
        page.get_by_role('button',name='Tải lên & kiểm tra').click(); page.wait_for_url('**/review')
        for key,value in {'skills':'Python Flask SQL pytest','experience':'3 years building REST APIs.','education':'Bachelor Computer Science.','projects':'Project: recruitment API with SQL and automated tests.','certifications':''}.items(): page.locator(f'textarea[name={key}]').fill(value)
        page.locator('form.panel [name=consent]').check()
        page.screenshot(path=str(out/'desktop-review.png'),full_page=True)
        page.get_by_role('button',name='Xác nhận & lưu hồ sơ').click(); page.wait_for_url('**/resumes')
        page.goto(job_url); page.get_by_role('button',name='Gửi ứng tuyển').click(); page.wait_for_url('**/applications/*'); application_url=page.url
        checks.append('candidate uploaded DOCX, confirmed profile, submitted immutable application'); logout(); login(hr)
        page.goto(application_url)
        if args.live_ai:
            page.get_by_role('button',name='Phân tích / đánh giá lại').click(timeout=120000)
            page.wait_for_load_state('networkidle',timeout=120000)
            if 'Đã phân tích' not in page.inner_text('main'): raise RuntimeError('Live AI did not produce a validated successful result; inspect page.')
            checks.append('LIVE combo analysis validated and persisted')
        page.locator('[name=status]').select_option('interview'); page.locator('[name=note]').fill('[MÔ PHỎNG] Mời trao đổi kỹ thuật về Flask và SQL.')
        page.get_by_role('button',name='Cập nhật trạng thái').click(); page.wait_for_load_state('networkidle')
        assert page.locator('main .badge').inner_text()=='Mời phỏng vấn'
        page.screenshot(path=str(out/'desktop-application.png'),full_page=True)
        checks.append('recruiter decision persisted and read back')
        page.set_viewport_size({'width':390,'height':844}); page.goto(application_url)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(out/'mobile-application.png'),full_page=True)
        logout(); page.goto(base+'/jobs'); assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('article .button').first.evaluate('(el)=>el.getBoundingClientRect().height < 65'), 'Mobile job action wraps excessively'
        page.screenshot(path=str(out/'mobile-jobs.png'),full_page=True)
        checks.append('desktop 1440 and mobile 390: no horizontal document overflow')
        browser.close()
    report={'checks':checks,'console_errors':errors,'job_url':job_url,'application_url':application_url,'live_ai':args.live_ai,'data':'explicitly synthetic','time_utc':stamp}
    (out/'smoke.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if errors: raise SystemExit(1)

if __name__=='__main__': main()
