from io import BytesIO
import pytest
from docx import Document


def make_docx(text='Python Flask API. 3 years building services.'):
    doc = Document(); doc.add_paragraph(text)
    stream = BytesIO(); doc.save(stream); stream.seek(0)
    return stream


def test_docx_reader(tmp_path):
    from recruitai.services.documents import read_document, DocumentError
    path=tmp_path/'resume.docx'; path.write_bytes(make_docx().read())
    assert 'Python Flask' in read_document(path)
    path.write_bytes(b'not a docx')
    with pytest.raises(DocumentError): read_document(path)


def test_document_guards(tmp_path):
    from recruitai.services.documents import read_document, DocumentError
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject
    path=tmp_path/'cv.pdf'
    writer=PdfWriter(); page=writer.add_blank_page(400,400)
    stream=DecodedStreamObject(); stream.set_data(b'BT /F1 12 Tf 10 10 Td (Python developer) Tj ET')
    page[NameObject('/Contents')]=writer._add_object(stream)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    with path.open('wb') as f: writer.write(f)
    assert 'Python' in read_document(path)
    writer=PdfWriter(); writer.add_blank_page(100,100)
    with path.open('wb') as f: writer.write(f)
    with pytest.raises(DocumentError): read_document(path)
    writer.encrypt('private')
    with path.open('wb') as f: writer.write(f)
    with pytest.raises(DocumentError): read_document(path)
    from zipfile import ZipFile, ZIP_DEFLATED
    path=tmp_path/'bomb.docx'
    with ZipFile(path,'w',ZIP_DEFLATED) as z: z.writestr('word/document.xml','x'*(21*1024*1024))
    with pytest.raises(DocumentError): read_document(path)
    path.write_bytes(make_docx('x'*40001).read())
    with pytest.raises(DocumentError): read_document(path)
    path=tmp_path/'wrong.txt'; path.write_bytes(make_docx().read())
    with pytest.raises(DocumentError): read_document(path)
