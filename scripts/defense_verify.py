"""Explicitly synthetic, real HTTP/browser/provider verification; no credentials logged."""
import json, secrets, sys, re, hashlib
from pathlib import Path
from io import BytesIO
from datetime import datetime, timezone
import requests
from docx import Document
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
BASE='http://127.0.0.1:5001';OUT=ROOT/'docs/evidence/defense';OUT.mkdir(exist_ok=True)
report={'live_ai':True,'synthetic':True,'screenshots':[],'console_errors':[]}
stamp=datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S');report['time_utc']=stamp

def account(role):
 s=requests.Session();password=secrets.token_urlsafe(24);email=f'defense-{role}-{stamp}-{secrets.token_hex(3)}@example.test'
 for route,data in [('/auth/register',{'name':'[MÔ PHỎNG] Defense '+role,'email':email,'password':password,'role':role}),('/auth/login',{'email':email,'password':password})]:
  text=s.get(BASE+route).text;csrf=re.search(r'name="csrf_token"[^>]*value="([^"]+)"',text)[1]
  r=s.post(BASE+route,data={**data,'csrf_token':csrf});r.raise_for_status()
 return s

def context(browser,s):
 c=browser.new_context(viewport={'width':1440,'height':1000});c.add_cookies([{'name':k.name,'value':k.value,'domain':'127.0.0.1','path':'/'} for k in s.cookies]);return c

with sync_playwright() as p:
 browser=p.chromium.launch();hr=account('recruiter');candidate=account('candidate');other=account('recruiter')
 page=context(browser,hr).new_page();page.on('pageerror',lambda e:report['console_errors'].append(str(e)))
 def capture(name):
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),name
  page.screenshot(path=str(OUT/(name+'.png')),full_page=True);report['screenshots'].append(name+'.png')
 page.goto(BASE+'/jobs/new')
 for key,value in {'title':'[MÔ PHỎNG] Requirements-v2 defense','company':'[MÔ PHỎNG] Lab','location':'Remote','description':'SYNTHETIC JD: Python required. AWS certification preferred. SQL optional. No real recruitment.','skills':'Python SQL'}.items():page.locator(f'[name={key}]').fill(value)
 for text,kind,weight,active in [('Python','mandatory','70',True),('AWS certification','preferred','30',True),('SQL','preferred','20',False)]:
  page.get_by_role('button',name='Thêm yêu cầu',exact=True).click();row=page.locator('[data-requirement-row]').last
  row.get_by_label('Nội dung yêu cầu').fill(text);row.get_by_label('Loại yêu cầu').select_option(kind);row.get_by_label('Trọng số').fill(weight)
  if not active:row.get_by_label('Áp dụng').uncheck()
 expected=json.loads(page.locator('[name=requirements_json]').input_value());capture('desktop-editor')
 page.set_viewport_size({'width':390,'height':844});capture('mobile-editor');page.get_by_role('button',name='Lưu vị trí').click();page.wait_for_url(re.compile(r'.*/jobs/\d+$'));job=page.url;report['job_url']=job
 page.goto(job+'/edit');assert json.loads(page.locator('[name=requirements_json]').input_value())==expected;report['browser_submission_readback']=expected
 doc=Document();doc.add_paragraph('SYNTHETIC CV: Python SQL. Built REST APIs using Python. No personal data.');buf=BytesIO();doc.save(buf);original=buf.getvalue()
 cp=context(browser,candidate).new_page();cp.goto(BASE+'/candidates/resumes');cp.locator('[type=file]').set_input_files({'name':'synthetic-defense.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','buffer':original});cp.get_by_role('button',name='Tải lên & kiểm tra').click();cp.wait_for_url('**/review')
 for k,v in {'skills':'Python SQL','experience':'Built REST APIs using Python.','education':'','projects':'','certifications':''}.items():cp.locator(f'textarea[name={k}]').fill(v)
 cp.locator('form.panel [name=consent]').check();cp.get_by_role('button',name='Xác nhận & lưu hồ sơ').click();cp.wait_for_url('**/resumes');cp.goto(job);cp.get_by_role('button',name='Gửi ứng tuyển').click();cp.wait_for_url('**/applications/*');application=cp.url;report['application_url']=application
 page.goto(application);page.get_by_role('button',name='Phân tích / đánh giá lại').click(timeout=150000);page.wait_for_load_state('networkidle',timeout=150000)
 from recruitai import create_app
 from recruitai.models import Analysis,Job,AuditEvent
 from recruitai.services.requirements import assess_requirements,aggregate
 app=create_app()
 with app.app_context():
  a=Analysis.query.filter_by(application_id=int(application.rsplit('/',1)[1])).order_by(Analysis.id.desc()).first()
  report['analysis']={'id':a.id,'status':a.status,'prompt_version':a.prompt_version,'model':a.model,'error':a.error,'result':a.result}
  assert a.prompt_version=='requirements-v2'
  if a.status=='complete':
   assess_requirements(a.result['assessment'],a.cv_snapshot['text'],a.jd_snapshot['requirements']);assert aggregate(a.result['assessment'],a.jd_snapshot['requirements'])==a.result['score'];report['source_quotes_and_persisted_aggregation_verified']=True
 for width,name in [(1440,'desktop-result'),(390,'mobile-result')]:page.set_viewport_size({'width':width,'height':1000 if width==1440 else 844});capture(name)
 # Download requires browser session (HTTP session predates browser's writes but remains valid).
 dl=hr.get(application+'/download');assert dl.status_code==200 and dl.content==original
 denied=[candidate.get(application+'/download').status_code,other.get(application+'/download').status_code,requests.get(application+'/download',allow_redirects=False).status_code];assert denied==[403,403,302]
 report['download']={'owner':200,'byte_identical':True,'candidate_other_anonymous':denied,'sha256':hashlib.sha256(dl.content).hexdigest()}
 queue=BASE+'/recruitment/applications?job='+job.rsplit('/',1)[1];page.goto(queue);report['queue_before_edit']=page.locator('main').inner_text();capture('mobile-queue');page.set_viewport_size({'width':1440,'height':1000});capture('desktop-queue')
 page.goto(job+'/edit');page.locator('[name=description]').fill('SYNTHETIC JD revised: Python required. AWS certification preferred. SQL optional.');page.get_by_role('button',name='Lưu vị trí').click();page.wait_for_url(job);page.goto(queue);report['queue_after_edit']=page.locator('main').inner_text()
 if report['analysis']['status']=='complete':assert 'Lỗi thời / cần đánh giá lại' in report['queue_after_edit']
 capture('desktop-stale');report['stale_verified']=report['analysis']['status']=='complete'
 browser.close()
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
assert report['analysis']['status']=='complete', 'Real provider failed; see sanitized verification.json'
assert not report['console_errors']
