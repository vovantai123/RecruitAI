from pathlib import Path
from zipfile import ZipFile
from docx import Document
from pypdf import PdfReader

MAX_TEXT = 40000


class DocumentError(ValueError): pass


def read_document(path):
    path = Path(path)
    if path.stat().st_size > 10*1024*1024:
        raise DocumentError('Tệp vượt giới hạn 10 MB.')
    try:
        if path.suffix.lower()=='.docx':
            with ZipFile(path) as z:
                if len(z.infolist())>1000 or sum(i.file_size for i in z.infolist())>20*1024*1024:
                    raise DocumentError('DOCX quá lớn sau giải nén (tối đa 20 MB).')
                if 'word/document.xml' not in z.namelist(): raise DocumentError('DOCX không hợp lệ.')
            doc = Document(path)
            text = '\n'.join([p.text for p in doc.paragraphs] + [cell.text for table in doc.tables for row in table.rows for cell in row.cells])
        elif path.suffix.lower()=='.pdf':
            if not path.read_bytes().startswith(b'%PDF-'): raise DocumentError('Nội dung tệp không phải PDF.')
            reader=PdfReader(path)
            if reader.is_encrypted: raise DocumentError('PDF được bảo vệ. Hãy xuất bản không khóa.')
            if len(reader.pages)>100: raise DocumentError('PDF vượt giới hạn 100 trang.')
            chunks=[]
            for page in reader.pages:
                chunks.append(page.extract_text() or '')
                if sum(map(len,chunks))>MAX_TEXT: raise DocumentError('CV vượt 40.000 ký tự. Hãy rút gọn; hệ thống không cắt bỏ nội dung.')
            text='\n'.join(chunks)
        else: raise DocumentError('Chỉ chấp nhận PDF hoặc DOCX.')
    except DocumentError: raise
    except Exception:
        raise DocumentError('Không đọc được tài liệu. Hãy tải PDF/DOCX hợp lệ.') from None
    if not text.strip(): raise DocumentError('Tài liệu không có văn bản. PDF ảnh cần OCR bên ngoài trước khi tải lên.')
    if len(text)>MAX_TEXT: raise DocumentError('CV vượt 40.000 ký tự. Hãy rút gọn; hệ thống không cắt bỏ nội dung.')
    return text.strip()
