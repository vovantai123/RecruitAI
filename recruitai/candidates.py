from pathlib import Path
from uuid import uuid4
from flask import Blueprint, request, render_template, redirect, abort, current_app, send_from_directory, flash
from flask_login import current_user
from werkzeug.utils import secure_filename
from .extensions import db
from .auth import roles
from .models import Resume, Application, audit
from .services.documents import read_document, DocumentError

bp=Blueprint('candidates',__name__,url_prefix='/candidates')
PROFILE_FIELDS={'skills':'Kỹ năng','experience':'Kinh nghiệm','education':'Học vấn','projects':'Dự án','certifications':'Chứng chỉ'}

def owned(rid):
    resume=db.get_or_404(Resume,rid)
    if resume.owner_id!=current_user.id: abort(403)
    return resume

@bp.route('/resumes',methods=['GET','POST'])
@roles('candidate')
def resumes():
    if request.method=='POST':
        file=request.files.get('file')
        if not file or not file.filename: abort(400,description='Chọn tệp PDF hoặc DOCX.')
        suffix=Path(file.filename).suffix.lower()
        if suffix not in ('.pdf','.docx'): abort(400,description='Chỉ chấp nhận PDF hoặc DOCX.')
        folder=Path(current_app.config['UPLOAD_FOLDER']); folder.mkdir(parents=True,exist_ok=True)
        stored=uuid4().hex+suffix; path=folder/stored
        try:
            file.save(path); text=read_document(path)
        except DocumentError as e:
            path.unlink(missing_ok=True); abort(400,description=str(e))
        resume=Resume(owner_id=current_user.id,original_name=(secure_filename(file.filename) or 'cv'+suffix)[:255],stored_name=stored,text=text,profile={})
        db.session.add(resume); db.session.flush(); audit('resume.upload',resume.id); db.session.commit()
        flash('Đã đọc văn bản. Hãy kiểm tra và xác nhận thông tin chuyên môn.','success')
        return redirect(f'/candidates/resumes/{resume.id}/review')
    return render_template('resumes.html',resumes=Resume.query.filter_by(owner_id=current_user.id).order_by(Resume.created_at.desc()).all())

@bp.route('/resumes/<int:rid>/review',methods=['GET','POST'])
@roles('candidate')
def review(rid):
    resume=owned(rid)
    if request.method=='POST':
        profile={key:request.form.get(key,'').strip() for key in PROFILE_FIELDS}
        if sum(map(len,profile.values()))>40000: abort(400,description='Hồ sơ chuyên môn vượt 40.000 ký tự.')
        if not any(profile.values()): abort(400,description='Điền ít nhất một mục chuyên môn từ CV trước khi xác nhận.')
        resume.profile=profile; resume.confirmed=True; resume.version+=1
        resume.consent=request.form.get('consent')=='yes'
        audit('resume.confirm',rid); db.session.commit()
        flash('Đã xác nhận hồ sơ. Thay đổi không sửa các đơn đã nộp.','success')
        return redirect('/candidates/resumes')
    return render_template('resume_review.html',resume=resume,fields=PROFILE_FIELDS)

@bp.post('/resumes/<int:rid>/extract')
@roles('candidate')
def extract_resume(rid):
    from .services import ai
    resume=owned(rid)
    if request.form.get('consent')!='yes': abort(400,description='Cần đồng ý trước khi gửi dữ liệu cho AI.')
    source=ai.redact(resume.text,[current_user.name,current_user.email])
    try:
        data=ai.extract(source,current_app.config['OPENAI_API_KEY'])
        resume.extraction=data
        resume.profile={key:'\n'.join(item['value'] for item in items) for key,items in data.items()}
        resume.confirmed=False; resume.version+=1
        audit('resume.extract',rid); db.session.commit()
        flash('Đã trích xuất. Kiểm tra bằng chứng và xác nhận trước khi sử dụng.','success')
    except ai.AIError as e: flash(str(e),'error')
    return redirect(f'/candidates/resumes/{rid}/review')

@bp.get('/resumes/<int:rid>/download')
@roles('candidate')
def download(rid):
    resume=owned(rid)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'],resume.stored_name,as_attachment=True,download_name=resume.original_name)

@bp.post('/resumes/<int:rid>/delete')
@roles('candidate')
def delete(rid):
    resume=owned(rid)
    if Application.query.filter_by(resume_id=rid).first(): abort(400,description='CV đã gắn với đơn ứng tuyển. Không xóa để bảo toàn lịch sử; liên hệ quản trị về yêu cầu dữ liệu.')
    path=Path(current_app.config['UPLOAD_FOLDER'])/resume.stored_name
    audit('resume.delete',rid); db.session.delete(resume); db.session.commit(); path.unlink(missing_ok=True)
    flash('Đã xóa CV.','success'); return redirect('/candidates/resumes')
