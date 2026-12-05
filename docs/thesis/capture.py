"""Capture screenshots of the running RecruitAI app for the thesis report.

Usage: .venv\\Scripts\\python docs/thesis/capture.py  (server must run on :5000)
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:5000'
OUT = Path(__file__).parent / 'img'
OUT.mkdir(parents=True, exist_ok=True)
PW = 'Demo!23456'

PUBLIC = [('home', '/'), ('jobs', '/jobs'), ('job_detail_public', '/jobs/9'),
          ('login', '/auth/login'), ('register', '/auth/register')]
ROLES = {
    'demo.uv1@recruitai.vn': [('cand_dashboard', '/dashboard'), ('cand_resumes', '/candidates/resumes'),
                              ('cand_review', '/candidates/resumes/9/review'), ('cand_job_apply', '/jobs/9'),
                              ('cand_applications', '/recruitment/applications'),
                              ('cand_app_detail', '/recruitment/applications/18')],
    'demo.ntd@recruitai.vn': [('rec_dashboard', '/dashboard'), ('rec_job_new', '/jobs/new'),
                              ('rec_job_edit', '/jobs/9/edit'), ('rec_job_detail', '/jobs/9'),
                              ('rec_queue', '/recruitment/applications'),
                              ('rec_app_detail', '/recruitment/applications/18')],
    'demo.admin@recruitai.vn': [('admin_dashboard', '/dashboard'), ('admin_panel', '/admin')],
}


def shot(page, name, path, full=False):
    page.goto(BASE + path, wait_until='networkidle')
    page.screenshot(path=str(OUT / f'{name}.png'), full_page=full)


with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome')
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
    page = ctx.new_page()
    for name, path in PUBLIC:
        shot(page, name, path)
    for email, pages in ROLES.items():
        ctx.clear_cookies()
        page.goto(BASE + '/auth/login')
        page.fill('input[name=email]', email)
        page.fill('input[name=password]', PW)
        page.click('form button')
        page.wait_for_url('**/dashboard')
        for name, path in pages:
            shot(page, name, path)
        if email.startswith('demo.ntd'):
            page.goto(BASE + '/recruitment/applications/18', wait_until='networkidle')
            page.evaluate("document.querySelector('.req')?.scrollIntoView({block:'start'}); window.scrollBy(0,-90)")
            page.screenshot(path=str(OUT / 'rec_evidence.png'))
            page.goto(BASE + '/jobs/9/edit', wait_until='networkidle')
            page.evaluate("document.querySelector('.requirement-editor')?.scrollIntoView({block:'start'}); window.scrollBy(0,-120)")
            page.screenshot(path=str(OUT / 'rec_requirements.png'))
    browser.close()
print('saved', len(list(OUT.glob('*.png'))), 'screenshots to', OUT)
