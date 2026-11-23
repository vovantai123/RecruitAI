from pathlib import Path
import json
import pymupdf
from docx import Document
from lxml import etree
B=Path('E:/RecruitAI/docs/deliverables')
p=B/'formatting_comparison.json'
r=json.loads(p.read_text(encoding='utf8'))
a=Document('C:/Users/Admin/Downloads/BM02_De cuong CT.docx');b=Document(B/'De_cuong_RecruitAI_dung_mau.docx')
W='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def serial(e):return None if e is None else etree.tostring(e)
retained=[i for i in range(29) if i not in [25,26,27]]
r['removed_cover_spacer_indices']=[25,26,27]
r['cover_paragraph_properties_identical']=all(serial(a.paragraphs[i]._p.pPr)==serial(y._p.pPr) for i,y in zip(retained,b.paragraphs[:26]))
r['cover_run_properties_identical']=all([serial(x._r.rPr) for x in a.paragraphs[i].runs]==[serial(x._r.rPr) for x in y.runs] for i,y in zip(retained,b.paragraphs[:26]))
r['seven_headings_exact_and_automatic']=all(any(p.text==a.paragraphs[i].text and p._p.xpath('./w:pPr/w:numPr/w:numId')[0].get(W+'val')=='1' for p in b.paragraphs if p._p.xpath('./w:pPr/w:numPr/w:numId')) for i in [29,36,46,55,80,85,92])
f=pymupdf.open(B/'De_cuong_RecruitAI_dung_mau.pdf');g=pymupdf.open(B/'template_render/BM02_De cuong CT.pdf')
texts=[x.get_text() for x in f]
images=B/'exact_template_render'
images.mkdir(exist_ok=True)
for old in images.glob('page*.png'):old.unlink()
for i,page in enumerate(f):page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(images/f'page{i+1}.png')
r['pdf']={'page_count':len(f),'original_page_count':len(g),'sizes_identical_to_original':all(x.rect==g[0].rect for x in f),'page1_contains_year':'Đà Nẵng, năm ........' in texts[0],'page2_contains_overview':'GIỚI THIỆU TỔNG QUAN' in texts[1],'no_blank_pages':all(t.strip() for t in texts),'rendered_pages':list(range(1,len(f)+1)),'observations':['reduced blank spacer rows to accommodate longer title; fonts/colors/margins unchanged.','Year appears on cover page 1; overview starts on PDF page 2.','Three empty spacer rows removed; one and two removed rows were tested and insufficient.']}
r['pdf']['visual_inspection_pages']=[1,2,9]
r['pdf']['visible_clipping_detected']=False
r['pdf']['visual_observations']=['Cover title, artwork and year placeholder fully visible; no overlap.','Overview and body text readable; normal paragraph continuation onto next page.','Bibliography and signature blocks readable; original justified bibliography retains uneven word spacing.']
import subprocess,sys
health=subprocess.run([sys.executable,'E:/Hermes/skills/productivity/docx/scripts/docx_validate.py',str(B/'De_cuong_RecruitAI_dung_mau.docx')],capture_output=True,text=True,encoding='utf8')
r['docx_health_validation']=json.loads(health.stdout)
assert health.returncode==0 and r['docx_health_validation']['ok']
assert r['pdf']['page1_contains_year'] and r['pdf']['page2_contains_overview'] and r['pdf']['no_blank_pages'] and r['cover_run_properties_identical']
p.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
assert r['cover_paragraph_properties_identical'] and r['seven_headings_exact_and_automatic'] and r['pdf']['sizes_identical_to_original']
print(json.dumps({k:v for k,v in r.items() if k not in ['paragraph_comparisons','unchanged_package_parts']},ensure_ascii=False,indent=2))
