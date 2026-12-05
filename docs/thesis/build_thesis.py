"""Build the RecruitAI graduation thesis (đồ án tốt nghiệp) as DOCX + PDF.

Layout follows the faculty sample DATN (ĐH Kiến trúc Đà Nẵng – Khoa CNTT): two covers, LỜI NÓI ĐẦU, CAM ĐOAN,
MỤC LỤC, DANH SÁCH CÁC BẢNG / HÌNH VẼ / KÝ HIỆU, chapters, TÀI LIỆU THAM KHẢO, ---Hết--- and signatures.
A4, margins L 3 / R 2 / T 2.5 / B 2.5 cm, Times New Roman 13, line spacing 1.3, running header on content pages.

The table of contents and the lists of tables/figures are Word TOC fields whose cached results are filled with
page numbers measured in Microsoft Word itself (build → open in Word via COM → read pages → rebuild until stable),
and the PDF is exported by Word, so the DOCX opened in Word and the PDF are identical. Without Word, the page
numbers are measured on a LibreOffice PDF instead.

Run:  python docs/thesis/build_thesis.py   (needs python-docx, pywin32 + Word, or PyMuPDF + LibreOffice)
Then: python docs/thesis/sync_de_cuong.py  (keeps the chapter list in the đề cương identical)
"""
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from content import INFO, FRONT, SUMMARY, INTRO, CHAPTERS, SYMBOLS, ABBREVIATIONS, REFERENCES, APPENDICES

ROMAN_SECTION = 3   # Word section numbers: 1 bìa, 2 trang nhận xét + tóm tắt, 3 phần đầu (i, ii…), 4 thân bài, 5 phụ lục

HERE = Path(__file__).parent
IMG = HERE / 'img'
DELIV = HERE.parent / 'deliverables'
NAME = 'Do_an_RecruitAI_Vo_Van_Tai'
SOFFICE = r'C:\Program Files\LibreOffice\program\soffice.exe'
FONT = 'Times New Roman'
TEXT_W = 16.0  # cm: 21 - 3 - 2
C, L, R, J = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.JUSTIFY
PPR_AFTER_BDR = ('w:shd', 'w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku', 'w:wordWrap', 'w:overflowPunct', 'w:topLinePunct',
                 'w:autoSpaceDE', 'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd', 'w:snapToGrid', 'w:spacing', 'w:ind',
                 'w:contextualSpacing', 'w:mirrorIndents', 'w:suppressOverlap', 'w:jc', 'w:textDirection', 'w:textAlignment',
                 'w:textboxTightWrap', 'w:outlineLvl', 'w:divId', 'w:cnfStyle', 'w:rPr', 'w:sectPr', 'w:pPrChange')
SECT_AFTER_BORDERS = ('w:lnNumType', 'w:pgNumType', 'w:cols', 'w:formProt', 'w:vAlign', 'w:noEndnote', 'w:titlePg',
                      'w:textDirection', 'w:bidi', 'w:rtlGutter', 'w:docGrid', 'w:printerSettings', 'w:sectPrChange')
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"')


def set_font(run, size=13, bold=None, italic=None, underline=None):
    run.font.name = FONT
    rf = run._element.get_or_add_rPr().get_or_add_rFonts()
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rf.set(qn(a), FONT)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if underline is not None:
        run.underline = underline
    return run


def fld(run, kind, text=None):
    if kind == 'instr':
        el = OxmlElement('w:instrText'); el.set(qn('xml:space'), 'preserve'); el.text = text
    else:
        el = OxmlElement('w:fldChar'); el.set(qn('w:fldCharType'), kind)
    run._r.append(el)
    return run


def norm(s):
    s = unicodedata.normalize('NFKC', s).replace('\u00a0', ' ')
    return re.sub(r'\s+', ' ', s).strip()


class Builder:
    def __init__(self, pages=None):
        self.pages = pages or {}
        self.d = Document()
        self.chapter = ''
        self.fig = self.tab = 0
        self.entries = []          # (kind, text) in document order: kind h1/h2/h3/fig/tab
        self.size = 13             # body text size (PL03: 13; phụ lục: 12)
        self.refs = self._number_refs()
        self._styles()

    # ---------- numbering for {fig:...} {tab:...} {ref:...} placeholders ----------
    @staticmethod
    def _number_refs():
        refs = {}
        appendix_blocks = [b for _, _, blocks in APPENDICES for b in blocks]
        for prefix, blocks in [(str(ci), blocks) for ci, (_, blocks) in enumerate(CHAPTERS, 1)] + [('PL', appendix_blocks)]:
            f = t = 0
            for b in blocks:
                if b[0] == 'img':
                    f += 1; refs[('fig', b[1])] = f'Hình {prefix}.{f}'
                elif b[0] == 'table':
                    t += 1; refs[('tab', b[1])] = f'Bảng {prefix}.{t}'
        n = 0
        for _, items in REFERENCES:             # references are numbered in list order (already sorted A–Z per group)
            for key, _ in items:
                n += 1; refs[('ref', key)] = f'[{n}]'
        return refs

    def sub(self, text):
        def rep(m):
            key = (m[1], m[2])
            if key not in self.refs:
                raise KeyError(f'Unknown reference {m[0]}')
            return self.refs[key]
        return re.sub(r'\{(fig|tab|ref):([^}]+)\}', rep, text)

    # ---------- styles ----------
    def _styles(self):
        st = self.d.styles
        n = st['Normal']
        n.font.name = FONT; n.font.size = Pt(13)
        rf = n.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
            rf.set(qn(a), FONT)
        pf = n.paragraph_format
        pf.line_spacing = 1.3; pf.space_after = Pt(6); pf.space_before = Pt(0)
        # PL03: tiêu đề chương/phần đậm 14 căn giữa, sau đó “để 2 dòng trống” (≈ 2 × 13 pt × 1,3);
        # mục 1.1 đậm 13; tiểu mục 1.1.1 đậm và nghiêng 13.
        for name, size, before, after in (('Heading 1', 14, 0, 34), ('Heading 2', 13, 10, 6), ('Heading 3', 13, 8, 4)):
            h = st[name]
            h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.italic = name == 'Heading 3'
            h.font.color.rgb = RGBColor(0, 0, 0)
            rf = h.element.get_or_add_rPr().get_or_add_rFonts()
            for a in list(rf.attrib):
                if a.endswith('Theme'):
                    del rf.attrib[a]
            for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
                rf.set(qn(a), FONT)
            p = h.paragraph_format
            p.space_before = Pt(before); p.space_after = Pt(after); p.keep_with_next = True; p.line_spacing = 1.3
            p.alignment = C if name == 'Heading 1' else L
        # PL03: chú dẫn bảng nằm trên bảng, chú dẫn hình nằm dưới hình; chữ thường, cỡ 13, giãn dòng 1,3, căn giữa.
        for nm in ('CaptionFigure', 'CaptionTable'):
            s = st.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = n; s.font.bold = False; s.font.italic = False; s.font.size = Pt(13)
            p = s.paragraph_format
            p.alignment = C; p.first_line_indent = Cm(0); p.line_spacing = 1.3
            if nm == 'CaptionTable':
                p.space_before = Pt(6); p.space_after = Pt(3); p.keep_with_next = True
            else:
                p.space_before = Pt(2); p.space_after = Pt(10)
        for lvl, bold, ind in ((1, True, 0), (2, True, 0.5), (3, False, 1.0)):
            s = st.add_style(f'toc {lvl}', WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = n; s.font.bold = bold; s.font.size = Pt(13)
            p = s.paragraph_format
            p.left_indent = Cm(ind); p.space_after = Pt(3 if lvl == 1 else 1); p.line_spacing = 1.2
            p.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        s = st.add_style('table of figures', WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = n; s.font.size = Pt(13)
        p = s.paragraph_format
        p.space_after = Pt(2); p.line_spacing = 1.2
        p.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        sec = self.d.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        # PL02 (bìa): lề trái 3,5 cm, phải 2,5 cm, trên/dưới 2,5 cm
        sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3.5), Cm(2.5), Cm(2.5), Cm(2.5)
        sec.header_distance = sec.footer_distance = Cm(1.6)

    # ---------- primitives ----------
    def para(self, text='', align=J, size=None, bold=False, italic=False, indent=True, after=6, before=0, left=None, style=None):
        size = size or self.size
        p = self.d.add_paragraph(style=style)
        p.alignment = align
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.space_before = Pt(before)
        if indent and align == J:
            p.paragraph_format.first_line_indent = Cm(1)
        if left is not None:
            p.paragraph_format.left_indent = Cm(left)
        self._runs(p, self.sub(text), size, bold, italic)
        return p

    @staticmethod
    def _runs(p, text, size=13, bold=False, italic=False):
        """Inline markup: **bold**, ~~italic~~."""
        b, i = False, False
        for part in re.split(r'(\*\*|~~)', text):
            if part == '**':
                b = not b
            elif part == '~~':
                i = not i
            elif part:
                set_font(p.add_run(part), size, bold or b, italic or i)

    def bullets(self, items, numbered=False, left=1.0):
        for i, it in enumerate(items, 1):
            p = self.d.add_paragraph()
            p.alignment = J
            pf = p.paragraph_format
            pf.left_indent = Cm(left); pf.first_line_indent = Cm(-0.6); pf.space_after = Pt(3)
            pf.tab_stops.add_tab_stop(Cm(left))
            self._runs(p, (f'{i}.\t' if numbered else '–\t') + self.sub(it), self.size)

    def page_break(self):
        """Break after the last paragraph (avoids an empty paragraph spilling onto a blank page)."""
        last = self.d.element.body[-2] if self.d.element.body[-1].tag == qn('w:sectPr') else self.d.element.body[-1]
        if last.tag == qn('w:p') and last.find(qn('w:pPr') + '/' + qn('w:sectPr')) is None and last.findall(qn('w:r')):
            r = OxmlElement('w:r'); br = OxmlElement('w:br'); br.set(qn('w:type'), 'page'); r.append(br); last.append(r)
        else:
            self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def heading(self, text, level, toc=True):
        h = self.d.add_heading(level=level)
        set_font(h.add_run(text), 14 if level == 1 else 13, True, level == 3)
        if toc:
            self.entries.append((f'h{level}', text))
        return h

    def caption(self, text, kind):
        """PL03: “Bảng 1.2 Tính năng kỹ thuật của X”, “Hình 1.1 Đặc tính của M …” – chữ thường, không dấu hai chấm."""
        if kind == 'fig':
            self.fig += 1; label = f'Hình {self.chapter}.{self.fig}'
        else:
            self.tab += 1; label = f'Bảng {self.chapter}.{self.tab}'
        full = f'{label} {text}'
        self.entries.append((kind, full))
        p = self.d.add_paragraph(style='CaptionFigure' if kind == 'fig' else 'CaptionTable')
        set_font(p.add_run(full), 13, False, False)

    def image(self, name, caption, width=15.5):
        p = self.d.add_paragraph(); p.alignment = C
        pf = p.paragraph_format
        pf.keep_with_next = True; pf.space_after = Pt(0); pf.space_before = Pt(6); pf.first_line_indent = Cm(0)
        pf.line_spacing = 1.0
        p.add_run().add_picture(str(IMG / name), width=Cm(width))
        self.caption(caption, 'fig')

    def _table(self, header, rows, widths, shade='DCE6F2', size=12, first_center=True):
        t = self.d.add_table(rows=1, cols=len(header)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        tr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); tr.append(th)
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]; c.text = ''
            pp = c.paragraphs[0]; pp.alignment = C
            pp.paragraph_format.space_after = Pt(0); pp.paragraph_format.line_spacing = 1.15
            set_font(pp.add_run(h), size, True)
            if shade:
                shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), shade)
                c._tc.get_or_add_tcPr().append(shd)
        center_first = first_center and header[0] in ('Mục', 'STT')
        for row in rows:
            new = t.add_row()
            cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true'); new._tr.get_or_add_trPr().append(cs)
            cells = new.cells
            for i, v in enumerate(row):
                cells[i].text = ''
                pp = cells[i].paragraphs[0]
                pp.paragraph_format.space_after = Pt(0); pp.paragraph_format.line_spacing = 1.15
                if i == 0 and center_first:
                    pp.alignment = C
                self._runs(pp, self.sub(str(v)), size)
        if widths:
            t.autofit = False
            tblPr = t._tbl.tblPr
            lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed')
            tblPr.insert_element_before(lay, 'w:tblCellMar', 'w:tblLook', 'w:tblCaption', 'w:tblDescription', 'w:tblPrChange')
            for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths):
                gc.set(qn('w:w'), str(int(Cm(w).twips)))
            for r in t.rows:
                for i, w in enumerate(widths):
                    r.cells[i].width = Cm(w)
        return t

    def table(self, caption, header, rows, widths=None):
        # PL03: chú dẫn bảng nằm TRÊN bảng. The caption is kept with the table and every row with the next one,
        # so a table that fits on one page is never split across pages; a longer table still breaks normally.
        self.caption(caption, 'tab')
        t = self._table(header, rows, widths)
        for k, row in enumerate(t.rows):
            for c in row.cells:
                for pp in c.paragraphs:
                    pp.paragraph_format.keep_with_next = k < len(t.rows) - 1

    def usecase(self, title, uc):
        self.para(title, L, bold=True, italic=True, indent=False, before=6, after=4)
        for label, key in (('Tác nhân', 'actor'), ('Mô tả', 'desc'), ('Điều kiện trước', 'pre')):
            self.para(f'**{label}:** {uc[key]}', J, indent=False, after=3)
        self.para('**Dòng sự kiện chính:**', L, indent=False, after=2)
        self.bullets(uc['main'], numbered=True)
        if uc.get('alt'):
            self.para('**Dòng sự kiện ngoại lệ:**', L, indent=False, after=2)
            self.bullets(uc['alt'])
        self.para(f'**Kết quả:** {uc["post"]}', J, indent=False, after=8)

    def render(self, blocks):
        for i, b in enumerate(blocks):
            kind = b[0]
            # a sentence introducing the next table stays on the same page as the table
            if kind == 'table' and i and blocks[i - 1][0] == 'p':
                self.d.paragraphs[-1].paragraph_format.keep_with_next = True
            if kind == 'h2': self.heading(b[1], 2)
            elif kind == 'h3': self.heading(b[1], 3)
            elif kind == 'lead':      # bold sub-title that is not a numbered heading (used in MỞ ĐẦU)
                p = self.para(b[1], L, bold=True, indent=False, before=6, after=3)
                p.paragraph_format.keep_with_next = True
            elif kind == 'h4':
                p = self.para(b[1], L, bold=True, italic=True, indent=False, after=2, left=0.5)
                p.paragraph_format.keep_with_next = True
            elif kind == 'p': self.para(b[1])
            elif kind == 'ul': self.bullets(b[1])
            elif kind == 'ol': self.bullets(b[1], numbered=True)
            elif kind == 'img': self.image(b[1], b[2], *(b[3:]))
            elif kind == 'table': self.table(*b[1:])
            elif kind == 'uc': self.usecase(b[1], b[2])
            elif kind == 'break': self.page_break()
            else:
                raise ValueError(kind)

    # ---------- page furniture ----------
    @staticmethod
    def _sect_insert(section, el):
        section._sectPr.insert_element_before(el, *SECT_AFTER_BORDERS) if el.tag == qn('w:pgBorders') else \
            section._sectPr.insert_element_before(el, *SECT_AFTER_BORDERS[2:])

    def _page_field(self, p, size):
        fld(set_font(p.add_run(), size), 'begin')
        fld(set_font(p.add_run(), size), 'instr', ' PAGE ')
        fld(set_font(p.add_run(), size), 'separate')
        set_font(p.add_run('1'), size)
        fld(set_font(p.add_run(), size), 'end')

    def _numbering(self, section, fmt, start):
        old = section._sectPr.find(qn('w:pgNumType'))
        if old is not None:
            section._sectPr.remove(old)
        pg = OxmlElement('w:pgNumType'); pg.set(qn('w:fmt'), fmt)
        if start is not None:
            pg.set(qn('w:start'), str(start))
        self._sect_insert(section, pg)

    @staticmethod
    def _border(p, side):
        bdr = OxmlElement('w:pBdr'); b = OxmlElement(f'w:{side}')
        for k, v in (('w:val', 'single'), ('w:sz', '6'), ('w:space', '1'), ('w:color', '000000')):
            b.set(qn(k), v)
        bdr.append(b)
        p._p.get_or_add_pPr().insert_element_before(bdr, *PPR_AFTER_BDR)

    def blank_furniture(self, section):
        """Unnumbered pages (trang nhận xét, tóm tắt): empty header and footer."""
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False

    def footer_numbers(self, section, fmt='decimal', start=1):
        """Phần đầu (lời nói đầu … danh sách ký hiệu): số trang La Mã ở giữa chân trang."""
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False
        p = section.footer.paragraphs[0]; p.alignment = C
        self._page_field(p, 12)
        self._numbering(section, fmt, start)

    def footer_main(self, section):
        """PL03: chân trang ghi sinh viên thực hiện, giảng viên hướng dẫn, số trang (Times New Roman cỡ 10)."""
        section.footer.is_linked_to_previous = False
        p = section.footer.paragraphs[0]; p.alignment = L
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.tab_stops.add_tab_stop(Cm(7.2))
        p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        set_font(p.add_run(f'Sinh viên thực hiện: {INFO["student"]}\tHướng dẫn: {INFO["advisor"]}\t'), 10)
        self._page_field(p, 10)
        self._border(p, 'top')
        self._numbering(section, 'decimal', 1)

    def footer_appendix(self, section):
        """PL03: phụ lục đánh số trang riêng từ 1, chân trang “Phụ lục … số trang”."""
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False
        p = section.footer.paragraphs[0]; p.alignment = L
        p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        set_font(p.add_run('Phụ lục\t'), 10)
        self._page_field(p, 10)
        self._numbering(section, 'decimal', 1)

    def running_header(self, section, text):
        """PL03: header là tên đề tài, Times New Roman nghiêng cỡ 10, căn giữa."""
        section.header.is_linked_to_previous = False
        p = section.header.paragraphs[0]; p.alignment = C
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.0
        r = set_font(p.add_run(text), 10, False, True)
        sp = OxmlElement('w:spacing'); sp.set(qn('w:val'), '-6')   # thu khoảng cách chữ 0,3 pt để tên đề tài dài vừa 1 dòng
        r._r.get_or_add_rPr().append(sp)
        self._border(p, 'bottom')

    def new_section(self, left=3.0, right=2.0):
        sec = self.d.add_section(WD_SECTION.NEW_PAGE)
        b = sec._sectPr.find(qn('w:pgBorders'))
        if b is not None:
            sec._sectPr.remove(b)
        sec.left_margin, sec.right_margin = Cm(left), Cm(right)       # PL03: lề trái 3 cm, phải 2 cm
        sec.top_margin = sec.bottom_margin = Cm(2.5)
        sec.header_distance = sec.footer_distance = Cm(1.6)            # PL03: header, footer cách mép 1,6 cm
        return sec

    # ---------- cover ----------
    def page_border(self, section):
        border = OxmlElement('w:pgBorders'); border.set(qn('w:offsetFrom'), 'text')
        for side in ('top', 'left', 'bottom', 'right'):
            e = OxmlElement(f'w:{side}')
            for k, v in (('w:val', 'thinThickSmallGap'), ('w:sz', '18'), ('w:space', '10'), ('w:color', '000000')):
                e.set(qn(k), v)
            border.append(e)
        self._sect_insert(section, border)

    def spine(self, paragraph):
        emu = 360000
        x, y, w, h = int(1.15 * emu), int(3.0 * emu), int(0.9 * emu), int(23.7 * emu)
        text = (f'{INFO["student"].upper()}\u2003\u2003ĐỀ TÀI: {INFO["title"]}\u2003\u2003{INFO["year"]}')
        xml = (f'<w:r {NS}><w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="251659264" '
               f'behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/>'
               f'<wp:positionH relativeFrom="page"><wp:posOffset>{x}</wp:posOffset></wp:positionH>'
               f'<wp:positionV relativeFrom="page"><wp:posOffset>{y}</wp:posOffset></wp:positionV>'
               f'<wp:extent cx="{w}" cy="{h}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:wrapNone/>'
               f'<wp:docPr id="9001" name="Gay bia"/><wp:cNvGraphicFramePr/>'
               f'<a:graphic><a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"><wps:wsp>'
               f'<wps:cNvSpPr txBox="1"/><wps:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
               f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></wps:spPr>'
               f'<wps:txbx><w:txbxContent><w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>'
               f'<w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:eastAsia="{FONT}" w:cs="{FONT}"/>'
               f'<w:b/><w:sz w:val="20"/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r></w:p></w:txbxContent></wps:txbx>'
               f'<wps:bodyPr rot="0" vert="vert270" wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr" anchorCtr="0">'
               f'<a:noAutofit/></wps:bodyPr></wps:wsp></a:graphicData></a:graphic></wp:anchor></w:drawing></w:r>')
        paragraph._p.append(parse_xml(xml))

    def cover(self, spine=False):
        p = self.para('TRƯỜNG ĐẠI HỌC KIẾN TRÚC ĐÀ NẴNG', C, 14, True, indent=False, after=0, before=6)
        if spine:
            self.spine(p)
        k = self.para('', C, indent=False, after=16)
        set_font(k.add_run('KHOA CÔNG NGHỆ THÔNG TIN'), 14, True, underline=True)
        logo = IMG / 'logo.png'
        if logo.exists():
            lp = self.d.add_paragraph(); lp.alignment = C; lp.paragraph_format.space_after = Pt(30)
            lp.paragraph_format.line_spacing = 1.0
            lp.add_run().add_picture(str(logo), width=Cm(3.4))
        # PL02: “ĐỒ ÁN TỐT NGHIỆP” 25 đậm; “NGÀNH: …” 16 đậm; “ĐỀ TÀI:” 14 đậm; tên đề tài đậm cỡ 20–30;
        # người hướng dẫn / sinh viên / mã số / lớp cỡ 14; “Đà Nẵng, …/…” 13 đậm. Mẫu không có dòng “Khóa”.
        self.para('ĐỒ ÁN TỐT NGHIỆP', C, 25, True, indent=False, after=4)
        self.para('NGÀNH: CÔNG NGHỆ THÔNG TIN', C, 16, True, indent=False, after=30)
        self.para('ĐỀ TÀI:', C, 14, True, indent=False, after=4)
        t = self.para(INFO['title'].upper(), C, 20, True, indent=False, after=48)
        t.paragraph_format.line_spacing = 1.15
        for label, value in (('Người hướng dẫn: ', INFO['advisor']), ('Sinh viên thực hiện: ', INFO['student'].upper()),
                             ('Mã số sinh viên: ', INFO['sid']), ('Lớp: ', INFO['klass'])):
            q = self.d.add_paragraph(); q.alignment = C; q.paragraph_format.space_after = Pt(2)
            set_font(q.add_run(label), 14); set_font(q.add_run(value), 14, True)
        self.para(f'Đà Nẵng, {INFO["date"]}', C, 13, True, indent=False, before=60, after=0)

    # ---------- generated lists (TOC fields with cached results) ----------
    def field_list(self, anchor, instr, items):
        """items: list of (style, text, page). Inserted before `anchor` as the cached result of a TOC field."""
        if not items:
            items = [('toc 1', 'Nhấn F9 trong Word để cập nhật.', '')]
        paras = []
        for style, text, page in items:
            p = anchor.insert_paragraph_before(style=style)
            bold = style in ('toc 1', 'toc 2') and text not in self.front_titles   # PL03: phần đầu in thường
            set_font(p.add_run(text), 13, bold)
            set_font(p.add_run('\t' + page), 13, bold)
            paras.append(p)
        first, last = paras[0], paras[-1]
        r_begin = OxmlElement('w:r'); r_instr = OxmlElement('w:r'); r_sep = OxmlElement('w:r'); r_end = OxmlElement('w:r')
        for r, kind in ((r_begin, 'begin'), (r_instr, 'instr'), (r_sep, 'separate'), (r_end, 'end')):
            if kind == 'instr':
                el = OxmlElement('w:instrText'); el.set(qn('xml:space'), 'preserve'); el.text = instr
            else:
                el = OxmlElement('w:fldChar'); el.set(qn('w:fldCharType'), kind)
            r.append(el)
        first_run = first.runs[0]._r
        first_run.addprevious(r_begin); first_run.addprevious(r_instr); first_run.addprevious(r_sep)
        last._p.append(r_end)

    def page_of(self, kind, text):
        return self.pages.get((kind, text)) or '00'

    def fill_lists(self, anchors):
        toc_items, tab_items, fig_items = [], [], []
        for kind, text in self.entries:
            page = self.page_of(kind, text)
            if kind.startswith('h'):
                toc_items.append((f'toc {kind[1]}', text, page))
            elif kind == 'tab':
                tab_items.append(('table of figures', text, page))
            else:
                fig_items.append(('table of figures', text, page))
        self.field_list(anchors['toc'], ' TOC \\o "1-3" \\h \\z \\u ', toc_items)
        self.field_list(anchors['tab'], ' TOC \\h \\z \\t "CaptionTable,1" ', tab_items)
        self.field_list(anchors['fig'], ' TOC \\h \\z \\t "CaptionFigure,1" ', fig_items)
        for a in anchors.values():
            a._p.getparent().remove(a._p)

    # ---------- document ----------
    def signature_block(self, lines, left=8.0):
        for line in lines:
            p = self.d.add_paragraph(); p.alignment = C
            p.paragraph_format.left_indent = Cm(left); p.paragraph_format.space_after = Pt(0)
            if line:
                set_font(p.add_run(line), 13, not line.startswith('Đà Nẵng'), line.startswith('Đà Nẵng'))

    def placeholder_page(self, note):
        """PL03: trang trắng để dán bản nhận xét (thay bằng bản nhận xét khi đóng quyển)."""
        p = self.para(note, C, 12, italic=True, indent=False, before=200, after=0)
        for r in p.runs:
            r.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

    def summary_page(self):
        """PL03: TÓM TẮT (đậm 14, căn giữa), để 01 dòng trống, tên đề tài, sinh viên, mã số SV, lớp; tối đa 1 trang."""
        self.para('TÓM TẮT', C, 14, True, indent=False, after=17)
        self.para(f'Tên đề tài: {INFO["title"]}', J, indent=False, after=2)
        self.para(f'Sinh viên thực hiện: {INFO["student"]}', J, indent=False, after=2)
        p = self.para(f'Mã số SV: {INFO["sid"]}\tLớp: {INFO["klass"]}', J, indent=False, after=8)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(8))
        for t in SUMMARY:
            self.para(t)

    def symbol_tables(self):
        """PL03: DANH SÁCH CÁC KÝ HIỆU, CHỮ VIẾT TẮT gồm hai phần “KÝ HIỆU:” và “CHỮ VIẾT TẮT:”."""
        for label, header, rows, widths in (
                ('KÝ HIỆU:', ['Ký hiệu', 'Diễn giải'], SYMBOLS, [3.4, 12.6]),
                ('CHỮ VIẾT TẮT:', ['STT', 'Chữ viết tắt', 'Nghĩa đầy đủ'],
                 [(i, a, b) for i, (a, b) in enumerate(ABBREVIATIONS, 1)], [1.4, 3.4, 11.2])):
            lp = self.para(label, L, bold=True, indent=False, before=6, after=4)
            lp.paragraph_format.keep_with_next = True
            t = self._table(header, rows, widths)
            for k, row in enumerate(t.rows):
                for c in row.cells:
                    for pp in c.paragraphs:
                        pp.paragraph_format.keep_with_next = k < len(t.rows) - 1
                        pp.paragraph_format.line_spacing = 1.0

    def build(self, out):
        self.front_titles = {t for t, _ in FRONT} | {'MỤC LỤC', 'DANH SÁCH CÁC BẢNG, HÌNH VẼ', 'DANH SÁCH CÁC KÝ HIỆU, CHỮ VIẾT TẮT'}
        # --- 1. bìa chính + bìa phụ (PL02) ---
        sec0 = self.d.sections[0]
        self.page_border(sec0)
        self.cover(spine=True); self.page_break(); self.cover()
        # --- 2. trang nhận xét GVHD, GVPB và tóm tắt (PL03; không đánh số trang) ---
        sec = self.new_section(); self.blank_furniture(sec)
        self.placeholder_page('Trang dành để dán bản Nhận xét của người hướng dẫn (mẫu BM05)')
        self.page_break()
        self.placeholder_page('Trang dành để dán bản Nhận xét của người phản biện (mẫu BM06)')
        self.page_break()
        self.summary_page()
        # --- 3. phần đầu: số trang La Mã từ Lời nói đầu ---
        sec = self.new_section(); self.footer_numbers(sec, 'lowerRoman', 1)
        for i, (title, paras) in enumerate(FRONT):
            if i:
                self.page_break()
            self.heading(title, 1)
            sig = []
            for t in paras:
                if t.startswith('>'):
                    sig.append(t[1:])
                elif t.startswith('!'):
                    self.para(t[1:], L, bold=True, italic=True, indent=False, before=6)
                else:
                    self.para(t)
            self.signature_block(sig)
        anchors = {}
        self.page_break(); self.heading('MỤC LỤC', 1)
        self.para('Trang', R, indent=False, after=2)
        anchors['toc'] = self.d.add_paragraph()
        self.page_break(); self.heading('DANH SÁCH CÁC BẢNG, HÌNH VẼ', 1)
        anchors['tab'] = self.d.add_paragraph()
        self.d.add_paragraph().paragraph_format.space_after = Pt(6)
        anchors['fig'] = self.d.add_paragraph()
        self.page_break(); self.heading('DANH SÁCH CÁC KÝ HIỆU, CHỮ VIẾT TẮT', 1)
        self.symbol_tables()
        # --- 4. thân bài: Mở đầu, các chương, tài liệu tham khảo (số trang từ 1, header + footer PL03) ---
        sec = self.new_section(); self.footer_main(sec); self.running_header(sec, INFO['title'])
        self.heading('MỞ ĐẦU', 1)
        self.render(INTRO)
        for ci, (title, blocks) in enumerate(CHAPTERS, 1):
            self.page_break()
            self.chapter, self.fig, self.tab = str(ci), 0, 0
            self.heading(title, 1); self.render(blocks)
        self.page_break(); self.heading('TÀI LIỆU THAM KHẢO', 1)
        for group, refs in REFERENCES:
            self.para(group, L, bold=True, indent=False, before=6)
            for key, ref in refs:
                # PL03: căn đều hai bên; cho phép xuống dòng sau “/” trong đường dẫn để không giãn chữ
                ref = re.sub(r'https?://\S+', lambda m: m[0].replace('/', '/​'), ref)
                p = self.para(f'{{ref:{key}}} {ref}', J, indent=False, after=4)
                p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1)
        # --- 5. phụ lục: đánh số trang riêng từ 1, chữ cỡ 12 (PL03) ---
        sec = self.new_section(); self.footer_appendix(sec)
        self.chapter, self.fig, self.tab = 'PL', 0, 0
        self.size = 12
        for i, (title, subtitle, blocks) in enumerate(APPENDICES):
            if i:
                self.page_break()
            h = self.heading(title, 1)
            h.paragraph_format.space_after = Pt(4)
            self.para(subtitle, C, 14, True, indent=False, after=24)
            self.render(blocks)
        self.size = 13
        self.fill_lists(anchors)
        self.d.core_properties.title = INFO['title']
        self.d.core_properties.author = INFO['student']
        self.d.save(out)
        return out


# ---------- PDF + page location ----------
def to_pdf(docx, outdir):
    subprocess.run([SOFFICE, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', str(outdir), str(docx)],
                   check=True, timeout=600, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Path(outdir) / (Path(docx).stem + '.pdf')


def locate(pdf, entries):
    import fitz
    header = norm(INFO['short'])
    pages = []
    with fitz.open(pdf) as doc:
        for pg in doc:
            H = pg.rect.height
            nums = [w[4] for w in pg.get_text('words') if w[1] > H - 70 and re.fullmatch(r'[ivxlcdm]+|\d+', w[4])]
            label = nums[-1] if nums else None
            lines = [norm(x) for x in pg.get_text('text').splitlines()]
            lines = [x for x in lines if x and x != header]
            if label and lines and lines[0] == label:
                lines = lines[1:]
            if label and lines and lines[-1] == label:
                lines = lines[:-1]
            pages.append((label, lines, ' '.join(lines)))
    found, ptr = {}, 0
    for kind, text in entries:
        t = norm(text)
        for i in range(ptr, len(pages)):
            label, lines, joined = pages[i]
            if label is None:
                continue
            if kind == 'h1':
                ok = bool(lines) and '.....' not in lines[0] and norm(' '.join(lines[:3])).startswith(t)
            else:
                ok = t in joined
            if ok:
                found[(kind, text)] = label; ptr = i
                break
    return found, len(pages)


def roman(n):
    out = ''
    for v, s in ((1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'),
                 (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v:
            out += s; n -= v
    return out


def word_layout(docx, entries, pdf=None):
    """Page numbers of every heading/caption as Microsoft Word lays the document out (optionally export PDF with Word).
    Returns (pages dict, page count) or None when Word is not available."""
    try:
        import pythoncom
        import win32com.client
    except ImportError:
        return None
    pythoncom.CoInitialize()
    word = None
    try:
        word = win32com.client.DispatchEx('Word.Application')
        word.Visible = False
        word.DisplayAlerts = 0
        doc = word.Documents.Open(str(docx), False, pdf is None, False)
        styles = {'Heading 1', 'Heading 2', 'Heading 3', 'CaptionFigure', 'CaptionTable'}
        seen = []
        for p in doc.Paragraphs:
            try:
                name = p.Style.NameLocal
            except Exception:
                continue
            if name in styles and p.Range.Text.strip():
                seen.append((norm(p.Range.Text), int(p.Range.Information(1)), int(p.Range.Information(2))))  # text, page, section
        count = doc.ComputeStatistics(2)
        if pdf is not None:
            doc.SaveAs2(str(pdf), 17)  # wdFormatPDF
        doc.Close(False)
    except Exception as e:
        print('Word không dùng được:', e)
        return None
    finally:
        if word is not None:
            try:
                word.Quit(False)
            except Exception:
                pass
        pythoncom.CoUninitialize()
    if [t for t, _, _ in seen] != [norm(t) for _, t in entries]:
        print('Word: danh sách tiêu đề không khớp, bỏ qua.')
        return None
    pages = {e: (roman(pg) if sec == ROMAN_SECTION else str(pg)) for e, (_, pg, sec) in zip(entries, seen)}
    return pages, count


def main():
    work = Path(tempfile.mkdtemp(prefix='thesis_'))
    docx = work / f'{NAME}.docx'
    pdf = work / f'{NAME}.pdf'
    pages, missing, engine = {}, [], 'Word'
    for attempt in range(1, 5):
        b = Builder(pages)
        b.build(docx)
        res = word_layout(docx, b.entries) if engine == 'Word' else None
        if res is None:                       # fallback: LibreOffice layout
            engine = 'LibreOffice'
            lo_pdf = to_pdf(docx, work)
            found, n = locate(lo_pdf, b.entries)
        else:
            found, n = res
        missing = [e for e in b.entries if e not in found]
        print(f'pass {attempt} ({engine}): {n} pages, located {len(found)}/{len(b.entries)} entries')
        if found == pages:
            break
        pages = found
    for e in missing:
        print('  not located:', e)
    if engine == 'Word':
        word_layout(docx, b.entries, pdf=pdf)  # PDF rendered by Word = exactly what Word shows
    else:
        pdf = to_pdf(docx, work)
    DELIV.mkdir(parents=True, exist_ok=True)
    # Thông báo nộp bài: file PDF đặt tên HoVaTen_MSSV.pdf (không dấu), ví dụ NguyenVanBinh_1852210067.pdf
    ascii_name = ''.join(c for c in unicodedata.normalize('NFD', INFO['student'].replace('đ', 'd').replace('Đ', 'D'))
                         if not unicodedata.combining(c)).replace(' ', '')
    submit = work / f'{ascii_name}_{INFO["sid"]}.pdf'
    shutil.copyfile(pdf, submit)
    for src in (docx, pdf, submit):
        dst = DELIV / src.name
        try:
            shutil.copyfile(src, dst)
            print('saved', dst)
        except PermissionError:
            alt = DELIV / (src.stem + '_moi' + src.suffix)
            shutil.copyfile(src, alt)
            print(f'{dst.name} đang mở trong chương trình khác → lưu tạm thành', alt)
    return 0 if not missing else 1


if __name__ == '__main__':
    sys.exit(main())
