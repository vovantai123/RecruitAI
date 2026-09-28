from pathlib import Path
from zipfile import ZipFile
import hashlib,json,re
import fitz
from docx import Document
from docx.oxml.ns import qn
OUT=Path(__file__).parent
review=OUT/'review';review.mkdir(exist_ok=True)
report={}
for name in ['De_cuong_RecruitAI_dong_bo','Huong_dan_trinh_bay_RecruitAI']:
 doc=Document(OUT/(name+'.docx'))
 text='\n'.join(p.text for p in doc.paragraphs)+'\n'+'\n'.join(c.text for t in doc.tables for r in t.rows for c in r.cells)
 (review/(name+'-docx.txt')).write_text(text,encoding='utf-8')
 pdf=fitz.open(OUT/(name+'.pdf')); pages=[];full=''
 for n,page in enumerate(pdf):
  txt=page.get_text();full+=txt+'\n'
  outside=[]
  for b in page.get_text('blocks'):
   if b[0]<0 or b[1]<0 or b[2]>page.rect.width+1 or b[3]>page.rect.height+1: outside.append(b[:4])
  pages.append({'page':n+1,'characters':len(txt),'first':txt[:100],'last':txt[-120:],'outside_page':outside})
  page.get_pixmap(matrix=fitz.Matrix(0.8,0.8)).save(review/(name+f'-{n+1:02d}.png'))
 (review/(name+'-pdf.txt')).write_text(full,encoding='utf-8')
 assert all(p['characters']>60 for p in pages)
 assert all(not p['outside_page'] for p in pages)
 assert 'combo' in full and 'TF' in full
 report[name]={'pages':len(pdf),'page_checks':pages,'docx_sha256':hashlib.sha256((OUT/(name+'.docx')).read_bytes()).hexdigest(),'pdf_sha256':hashlib.sha256((OUT/(name+'.pdf')).read_bytes()).hexdigest()}
 if name.startswith('De_'):
  hs=[p.text for p in doc.paragraphs if p.style.name=='Heading 1'];assert len(hs)==7,hs
  orig=ZipFile('C:/Users/Admin/Downloads/De_cuong_Tuyen_dung_thong_minh_AI.docx');cur=ZipFile(OUT/(name+'.docx'))
  assert orig.read('word/media/image1.png')==cur.read('word/media/image1.png')
  origdoc=Document('C:/Users/Admin/Downloads/De_cuong_Tuyen_dung_thong_minh_AI.docx')
  assert [p.text for p in doc.paragraphs[:29]]==[p.text for p in origdoc.paragraphs[:29]]
  report[name]['seven_sections']=hs;report[name]['cover_art_byte_identical']=True;report[name]['cover_text_preserved']=True
report['traceability_entries']=len(json.loads((OUT/'traceability.json').read_text(encoding='utf-8')))
(OUT/'document-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
