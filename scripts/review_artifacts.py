from pathlib import Path
import json
from PIL import Image,ImageOps,ImageDraw
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];out=ROOT/'docs/deliverables';report=json.loads((out/'document-verification.json').read_text(encoding='utf-8'))
for name,entry in report.items():
 if not isinstance(entry,dict):continue
 # Remove obsolete page renders left over from earlier document versions.
 for f in (out/'review').glob(name+'-*.png'):
  if f.stem.rsplit('-',1)[-1].isdigit() and int(f.stem.rsplit('-',1)[-1])>entry['pages']:f.unlink()
 images=[out/'review'/f'{name}-{n:02d}.png' for n in range(1,entry['pages']+1)]
 for start in range(0,len(images),4):
  canvas=Image.new('RGB',(1000,1460),'#cccccc');draw=ImageDraw.Draw(canvas)
  for idx,path in enumerate(images[start:start+4]):
   image=Image.open(path);image.thumbnail((490,700));x=(idx%2)*500;y=(idx//2)*730;canvas.paste(image,(x,y+25));draw.text((x+10,y+5),path.stem,fill='black')
  canvas.save(out/'review'/f'{name}-sheet-{start//4+1}.png')
# Render actual server HTML using a test-client authenticated synthetic session,
# then current local stylesheet/script; no provider call or account secrets.
import sys
sys.path.insert(0,str(ROOT))
from recruitai import create_app
from recruitai.models import User
app=create_app();c=app.test_client()
with app.app_context():uid=User.query.filter_by(role='recruiter').first().id
with c.session_transaction() as s:s['_user_id']=str(uid);s['_fresh']=True
html=c.get('/jobs/new').get_data(as_text=True)
with sync_playwright() as p:
 b=p.chromium.launch();page=b.new_page(viewport={'width':390,'height':844});page.set_content(html)
 page.add_style_tag(path=str(ROOT/'recruitai/static/app.css'));page.add_script_tag(path=str(ROOT/'recruitai/static/app.js'))
 page.get_by_role('button',name='Thêm yêu cầu',exact=True).click();page.get_by_label('Nội dung yêu cầu').fill('Python');row=page.locator('[data-requirement-row]');row.scroll_into_view_if_needed()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert row.get_by_label('Áp dụng').evaluate('(e)=>getComputedStyle(e.parentElement).display')=='flex'
 page.screenshot(path=str(ROOT/'docs/evidence/defense/mobile-editor-refined.png'),full_page=True);b.close()
print('Contact sheets and refined mobile screenshot created.')
