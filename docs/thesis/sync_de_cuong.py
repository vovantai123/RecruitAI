"""Đồng bộ danh sách chương ở mục NỘI DUNG NGHIÊN CỨU của đề cương với các chương trong content.py, rồi xuất lại PDF.

Chạy (từ docs/thesis):  python sync_de_cuong.py
Cần python-docx và LibreOffice. Định dạng các dòng giữ nguyên theo dòng chương / dòng mục đầu tiên đang có trong đề cương.
"""
import copy
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document

from content import CHAPTERS

HERE = Path(__file__).parent
DOCX = HERE.parent / 'deliverables' / 'De_cuong_RecruitAI_dung_mau.docx'
SOFFICE = r'C:\Program Files\LibreOffice\program\soffice.exe'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def chapter_name(title):
    """'CHƯƠNG 4: THIẾT KẾ ... RECRUITAI' -> 'Thiết kế ... RecruitAI' (giữ nguyên các từ viết hoa riêng)."""
    name = title.split(':', 1)[1].strip().lower()
    name = name[:1].upper() + name[1:]
    keep = {'recruitai': 'RecruitAI', 'cv': 'CV', 'ai': 'AI', 'web': 'web'}
    return re.sub(r'\b(recruitai|cv|ai)\b', lambda m: keep[m[1]], name)


def main():
    # Như ví dụ trong BM02: chương 1 liệt kê đến mục cấp 3 (1.1.1 Tổng quan, 1.1.2 Tình hình nghiên cứu),
    # các chương còn lại liệt kê mục cấp 2.
    lines = []
    for ci, (title, blocks) in enumerate(CHAPTERS, 1):
        lines.append(('chapter', f'Chương {ci}: {chapter_name(title)}'))
        for b in blocks:
            if b[0] == 'h2' or (b[0] == 'h3' and ci == 1):
                num, text = b[1].split(' ', 1)
                lines.append(('section' if b[0] == 'h2' else 'subsection', f'{num.rstrip(".")}. {text}'))
    d = Document(DOCX)
    ps = d.paragraphs
    start = next(i for i, p in enumerate(ps) if p.text.strip() == 'NỘI DUNG NGHIÊN CỨU')
    first = last = start + 1
    if not ps[first].text.strip().startswith('Chương 1'):
        sys.exit('Không tìm thấy danh sách chương sau mục NỘI DUNG NGHIÊN CỨU.')
    while last + 1 < len(ps) and (ps[last + 1].text.strip().startswith('Chương ') or re.match(r'\d+\.\d', ps[last + 1].text.strip())):
        last += 1
    tpl = {'chapter': copy.deepcopy(ps[first]._p), 'section': copy.deepcopy(ps[first + 1]._p)}
    sub = copy.deepcopy(tpl['section'])
    ind = sub.find(f'{W}pPr/{W}ind')
    if ind is not None:
        left = int(ind.get(f'{W}left') or ind.get(f'{W}start') or 0)
        ind.set(f'{W}left', str(left + 284))  # thụt thêm 0,5 cm cho mục cấp 3
    tpl['subsection'] = sub
    anchor = ps[last + 1]._p
    for p in ps[first:last + 1]:
        p._p.getparent().remove(p._p)
    for kind, text in lines:
        el = copy.deepcopy(tpl[kind])
        runs = el.findall(W + 'r')
        for r in runs[1:]:
            el.remove(r)
        runs[0].find(W + 't').text = text
        anchor.addprevious(el)
    d.save(DOCX)
    print(f'Đã cập nhật {len(lines)} dòng ({len(CHAPTERS)} chương); PDF xuất bằng', export_pdf(DOCX, DOCX.with_suffix('.pdf')))


def export_pdf(docx, pdf):
    """Export with Microsoft Word when available (same layout the user sees), else LibreOffice."""
    try:
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        word = win32com.client.DispatchEx('Word.Application')
        try:
            word.Visible = False; word.DisplayAlerts = 0
            doc = word.Documents.Open(str(docx), False, True, False)
            doc.SaveAs2(str(pdf), 17)
            doc.Close(False)
        finally:
            word.Quit(False)
            pythoncom.CoUninitialize()
        return 'Word'
    except Exception:
        out = Path(tempfile.mkdtemp(prefix='decuong_'))
        subprocess.run([SOFFICE, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', str(out), str(docx)],
                       check=True, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.copyfile(out / (Path(docx).stem + '.pdf'), pdf)
        return 'LibreOffice'


if __name__ == '__main__':
    main()
